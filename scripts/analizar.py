#!/usr/bin/env python3
"""Deterministic breakdown of a reference video: cuts, motion, frames, audio, voice.

Usage:
    python3 analizar.py VIDEO.mp4 [--info VIDEO.info.json] [--out DIR]
                        [--cut-threshold 0.3] [--no-transcribe] [--lang es]

Writes into DIR (default: <video>_analisis/ next to the video):
    resumen.md           human/agent readable summary: metrics, specs, shot list,
                         audio hits, transcript with timestamps, image index
    analisis.json        same data, machine readable
    hoja-general-NN.jpg  1 frame per second, 6 columns (read left→right, top→bottom)
    hoja-gancho.jpg      first 3 s at 6 fps (the hook, 18 frames)
    hoja-planos.jpg      first frame of every shot, in order (shot 1 = first cell)
    planos/plano_NNN.jpg the same frames, full size, to open one by one
    audio.wav            16 kHz mono, for transcription
    transcripcion.json   word-level transcript (when a transcriber is available)

Needs ffmpeg/ffprobe. Transcription uses `uvx --from mlx-whisper mlx_whisper`
on Apple Silicon, otherwise `uvx --from openai-whisper whisper`; skip with
--no-transcribe. No drawtext is used, so it works on minimal ffmpeg builds.
"""
import argparse
import json
import math
import platform
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

COLS = 6


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"Falló: {' '.join(cmd[:6])}…\n{r.stderr[-800:]}")
    return r


def probe(video: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(video)])
    data = json.loads(r.stdout)
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    num, den = (v.get("avg_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 30.0
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = abs(int(sd["rotation"]))
    if rot in (90, 270):
        w, h = h, w
    g = math.gcd(w, h)
    return {
        "duracion_s": round(float(data["format"]["duration"]), 2),
        "ancho": w, "alto": h,
        "relacion": f"{w // g}:{h // g}",
        "formato": "vertical" if h > w * 1.2 else ("horizontal" if w > h * 1.2 else "cuadrado/4:5"),
        "fps": round(fps, 2),
        "tiene_audio": any(s["codec_type"] == "audio" for s in data["streams"]),
    }


def scene_scores(video: Path, out: Path) -> list[tuple[float, float]]:
    """Per-frame change score (0–1) between consecutive frames."""
    meta = out / "_scores.txt"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-an", "-vf",
         f"scale=320:-2,select='gte(scene,0)',metadata=print:file={meta}", "-f", "null", "-"])
    scores, t = [], None
    for line in meta.read_text().splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1))
        m = re.search(r"lavfi\.scene_score=([\d.]+)", line)
        if m and t is not None:
            scores.append((t, float(m.group(1))))
    meta.unlink(missing_ok=True)
    return scores


def detect_cuts(scores, threshold: float, min_gap: float = 0.25) -> list[float]:
    cuts = []
    for t, s in scores:
        if s >= threshold and (not cuts or t - cuts[-1] >= min_gap):
            cuts.append(round(t, 2))
    return cuts


def detect_partial(scores, cuts: list[float], min_gap: float = 0.25) -> list[float]:
    """Changes that are not full-frame cuts: a cut inside a window/grid, a text slam, a flash.

    A frame counts when its change is >= 0.04 and >= 8x the median of the previous second.
    """
    out = []
    for i, (t, s) in enumerate(scores):
        prev = [v for (_, v) in scores[max(0, i - 30):i]]
        if len(prev) < 5:
            continue
        base = max(statistics.median(prev), 0.002)
        if s >= 0.04 and s >= 8 * base and all(abs(t - c) > 0.15 for c in cuts) \
                and (not out or t - out[-1] >= min_gap):
            out.append(round(t, 2))
    return out


def tile(frames_glob_dir: Path, pattern: str, dest: Path, rows: int) -> None:
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(frames_glob_dir / pattern),
         "-vf", f"tile={COLS}x{rows}:padding=6:margin=6:color=white", "-q:v", "3", "-frames:v", "1", str(dest)])


def grab(video: Path, t: float, dest: Path, width: int = 360) -> None:
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", str(video),
         "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3", str(dest)])


def sheets(video: Path, out: Path, info: dict, shots: list[dict]) -> dict:
    dur = info["duracion_s"]
    # General: 1 fps, 6x5 = 30 s per sheet.
    per_sheet = COLS * 5
    gen_rows = 5 if dur > per_sheet else max(1, math.ceil(math.ceil(dur) / COLS))
    for old in out.glob("hoja-general-*.jpg"):
        old.unlink()
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
         f"fps=1,scale=240:-2,tile={COLS}x{gen_rows}:padding=6:margin=6:color=white",
         "-q:v", "3", str(out / "hoja-general-%02d.jpg")])
    generales = sorted(p.name for p in out.glob("hoja-general-*.jpg"))
    # Hook: first 3 s at 6 fps = 18 frames.
    run(["ffmpeg", "-v", "error", "-y", "-t", "3", "-i", str(video), "-vf",
         f"fps=6,scale=300:-2,tile={COLS}x3:padding=6:margin=6:color=white",
         "-frames:v", "1", "-q:v", "3", str(out / "hoja-gancho.jpg")])
    # Shots: first frame (+0.12 s) of each shot.
    pdir = out / "planos"
    pdir.mkdir(exist_ok=True)
    for old in pdir.glob("plano_*.jpg"):
        old.unlink()
    thumbs = out / "_thumbs"
    thumbs.mkdir(exist_ok=True)
    for i, sh in enumerate(shots, 1):
        t = min(sh["inicio"] + 0.12, max(dur - 0.05, 0))
        grab(video, t, pdir / f"plano_{i:03d}.jpg", width=720)
        grab(video, t, thumbs / f"{i:03d}.jpg", width=240)
    rows = max(1, math.ceil(len(shots) / COLS))
    if shots:
        tile(thumbs, "%03d.jpg", out / "hoja-planos.jpg", rows)
    shutil.rmtree(thumbs, ignore_errors=True)
    return {"generales": generales, "segundos_por_hoja_general": per_sheet,
            "gancho": "hoja-gancho.jpg", "planos": "hoja-planos.jpg" if shots else None}


def audio_analysis(video: Path, out: Path) -> dict:
    wav = out / "audio.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    # Integrated loudness + momentary loudness every 100 ms.
    r = run(["ffmpeg", "-v", "info", "-nostats", "-i", str(video), "-vn", "-af",
             "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M", "-f", "null", "-"], check=False)
    text = r.stderr
    integ = re.findall(r"I:\s+(-?[\d.]+) LUFS", text)
    lra = re.findall(r"LRA:\s+(-?[\d.]+) LU", text)
    mom, t = [], None
    for line in text.splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1))
        m = re.search(r"lavfi\.r128\.M=(-?[\d.]+|-inf)", line)
        if m and t is not None and m.group(1) != "-inf":
            mom.append((round(t, 2), float(m.group(1))))
    # Hits: momentary loudness jumps ≥ 6 LU over the median of the previous second.
    hits = []
    for i, (t, m) in enumerate(mom):
        window = [v for (tt, v) in mom[max(0, i - 10):i] if v > -70]
        if len(window) < 4:
            continue
        base = statistics.median(window)
        if m - base >= 6 and m > -40 and (not hits or t - hits[-1]["t"] >= 0.4):
            hits.append({"t": t, "salto_lu": round(m - base, 1)})
    # Silences.
    r = run(["ffmpeg", "-v", "info", "-nostats", "-i", str(video), "-vn", "-af",
             "silencedetect=noise=-35dB:d=0.3", "-f", "null", "-"], check=False)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    silences = [{"inicio": round(s, 2), "fin": round(e, 2)} for s, e in zip(starts, ends)]
    return {
        "lufs_integrado": float(integ[-1]) if integ else None,
        "rango_lra": float(lra[-1]) if lra else None,
        "golpes": hits,
        "silencios": silences,
        "wav": wav.name,
    }


def transcribe(out: Path, lang: str | None) -> dict:
    wav = out / "audio.wav"
    tdir = out / "_whisper"
    tdir.mkdir(exist_ok=True)
    apple = platform.system() == "Darwin" and platform.machine() == "arm64"
    if not shutil.which("uvx"):
        return {"estado": "omitida: falta uv/uvx"}
    if apple:
        cmd = ["uvx", "--from", "mlx-whisper", "mlx_whisper", str(wav), "--model",
               "mlx-community/whisper-large-v3-turbo", "--word-timestamps", "True",
               "--output-format", "json", "--output-dir", str(tdir)]
    else:
        cmd = ["uvx", "--from", "openai-whisper", "whisper", str(wav), "--model", "turbo",
               "--word_timestamps", "True", "--output_format", "json", "--output_dir", str(tdir)]
    if lang:
        cmd += ["--language", lang]
    r = run(cmd, check=False)
    files = list(tdir.glob("*.json"))
    if r.returncode != 0 or not files:
        return {"estado": f"falló: {r.stderr.strip()[-300:]}"}
    data = json.loads(files[0].read_text())
    (out / "transcripcion.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    shutil.rmtree(tdir, ignore_errors=True)
    segs = [s for s in data.get("segments", []) if s.get("text", "").strip()]
    words = sum(len(s.get("text", "").split()) for s in segs)
    no_speech = statistics.mean([s.get("no_speech_prob", 0) for s in segs]) if segs else 1.0
    texts = [s.get("text", "").strip() for s in segs]
    repeated = len(texts) > 3 and len(set(texts)) <= len(texts) / 2
    detected = data.get("language")
    sospecha = []
    if no_speech > 0.5:
        sospecha.append(f"no_speech_prob medio {no_speech:.2f}")
    if repeated:
        sospecha.append("segmentos repetidos")
    fillers = ("thank you", "thanks for watching", "gracias por ver", "subtítulos", "subscribe", "música")
    joined = " ".join(texts).lower()
    if words and words <= 6 and any(f in joined for f in fillers):
        sospecha.append(f"frase típica de relleno («{joined[:40]}»)")
    if re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", joined):
        sospecha.append("caracteres japoneses/chinos")
    if lang is None and detected not in ("es", "en", "pt"):
        sospecha.append(f"idioma detectado «{detected}»")
    return {
        "estado": "ok",
        "idioma": detected,
        "palabras": words,
        "segmentos": [{"inicio": round(s["start"], 2), "fin": round(s["end"], 2),
                       "texto": s.get("text", "").strip(),
                       "no_speech": round(s.get("no_speech_prob", 0), 2)} for s in segs],
        "posible_alucinacion": "; ".join(sospecha) or None,
    }


def metrics(info_path: Path | None) -> dict:
    if not info_path or not info_path.exists():
        return {}
    d = json.loads(info_path.read_text())
    likes, comments, views = d.get("like_count"), d.get("comment_count"), d.get("view_count")
    m = {
        "cuenta": d.get("channel") or d.get("uploader_id") or d.get("uploader"),
        "nombre": d.get("uploader"),
        "fecha": d.get("upload_date"),
        "url": d.get("webpage_url"),
        "likes": likes, "comentarios": comments, "vistas": views,
        "caption": d.get("description"),
    }
    if likes:
        m["comentarios_por_100_likes"] = round(100 * (comments or 0) / likes, 1)
    if views and likes:
        m["likes_por_100_vistas"] = round(100 * likes / views, 2)
    return m


def fmt_t(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


def write_summary(out: Path, video: Path, data: dict) -> None:
    v, mo, sh, au, tr, im = (data["video"], data["movimiento"], data["planos"],
                             data.get("audio"), data.get("transcripcion"), data["imagenes"])
    me = data.get("metricas") or {}
    L = [f"# Análisis técnico · {video.name}", ""]
    if me:
        L += ["## Métricas", f"- Cuenta: @{me.get('cuenta')} ({me.get('nombre')}) · fecha {me.get('fecha')}",
              f"- URL: {me.get('url')}",
              f"- Likes {me.get('likes')} · comentarios {me.get('comentarios')} · vistas {me.get('vistas')}",
              f"- Comentarios por cada 100 likes: {me.get('comentarios_por_100_likes')}"
              + (f" · likes por cada 100 vistas: {me.get('likes_por_100_vistas')}" if me.get('likes_por_100_vistas') else ""),
              "", "Caption:", "", "> " + (me.get("caption") or "").replace("\n", "\n> "), ""]
    L += ["## Ficha técnica",
          f"- {v['duracion_s']} s · {v['ancho']}×{v['alto']} ({v['relacion']}, {v['formato']}) · {v['fps']} fps",
          f"- Planos: {sh['total']} · cortes por segundo {sh['cortes_por_segundo']} · plano medio {sh['plano_medio_s']} s"
          f" · plano más largo {sh['plano_mas_largo_s']} s",
          f"- Imagen cambiando (cambio de píxeles; no es lo mismo que cámara en movimiento): {mo['pct_cuadros_con_cambio']} % de los cuadros"
          f" · cuadros casi quietos {mo['pct_cuadros_quietos']} %",
          f"- Cambios parciales (corte dentro de una ventana o grilla, golpe de texto, flash): {len(sh['cambios_parciales'])}"
          + (" en " + ", ".join(f"{t} s" for t in sh["cambios_parciales"][:40]) if sh["cambios_parciales"] else ""),
          f"- Cambios visuales en total por segundo: {sh['cambios_visuales_por_segundo']}",
          f"- Primer corte en {sh['primer_corte_s']} s" if sh['primer_corte_s'] is not None else "- Sin cortes duros detectados",
          ""]
    if au:
        L += ["## Audio",
              f"- Loudness integrado {au['lufs_integrado']} LUFS · rango {au['rango_lra']} LU",
              f"- Golpes de sonido (saltos ≥ 6 LU, candidatos a SFX o acentos): {len(au['golpes'])}",
              "  " + ", ".join(f"{g['t']} s" for g in au["golpes"][:60]),
              f"- Silencios ≥ 0,3 s: " + (", ".join(f"{s['inicio']}–{s['fin']} s" for s in au["silencios"]) or "ninguno"),
              ""]
    L += ["## Planos (hoja-planos.jpg: el plano 1 es la primera celda, 6 por fila)",
          "| # | inicio | dura | cambio medio | golpes de audio dentro |", "|---|---|---|---|---|"]
    for i, s in enumerate(sh["lista"], 1):
        L.append(f"| {i} | {fmt_t(s['inicio'])} | {s['duracion']} s | {s['cambio_medio']} | {s['golpes']} |")
    L.append("")
    if tr:
        L += ["## Voz y texto hablado"]
        if tr.get("estado") != "ok":
            L.append(f"- Transcripción {tr.get('estado')}")
        else:
            L.append(f"- Idioma {tr['idioma']} · {tr['palabras']} palabras"
                     + (f" · {round(tr['palabras'] / v['duracion_s'], 2)} palabras/s" if v['duracion_s'] else ""))
            if tr.get("posible_alucinacion"):
                L.append(f"- ⚠️ Posible alucinación ({tr['posible_alucinacion']}): probablemente no hay voz, solo música. Verificalo escuchando o mirando las hojas.")
            L += [""] + [f"- `{fmt_t(s['inicio'])}` {s['texto']}" for s in tr["segmentos"]]
        L.append("")
    L += ["## Imágenes para mirar",
          f"- Gancho (0–3 s a 6 fps): `{im['gancho']}`",
          f"- Un cuadro por plano: `{im['planos']}` (grandes en `planos/`)",
          f"- Un cuadro por segundo ({im['segundos_por_hoja_general']} s por hoja): "
          + ", ".join(f"`{g}`" for g in im["generales"]), ""]
    (out / "resumen.md").write_text("\n".join(L))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--info", help="info.json de yt-dlp (por defecto, el que está al lado del video)")
    ap.add_argument("--out", help="Carpeta de salida")
    ap.add_argument("--cut-threshold", type=float, default=0.3,
                    help="Umbral de cambio para contar un corte (0.2 más sensible, 0.4 menos)")
    ap.add_argument("--no-transcribe", action="store_true")
    ap.add_argument("--lang", help="Forzar idioma de la voz (es, en…)")
    args = ap.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("Falta ffmpeg/ffprobe.")
    video = Path(args.video).expanduser().resolve()
    out = Path(args.out).expanduser() if args.out else video.with_name(video.stem + "_analisis")
    out.mkdir(parents=True, exist_ok=True)
    info_path = Path(args.info).expanduser() if args.info else video.with_suffix(".info.json")
    if not info_path.exists():
        info_path = video.with_name(video.stem + ".info.json")

    info = probe(video)
    scores = scene_scores(video, out)
    cuts = detect_cuts(scores, args.cut_threshold)
    partial = detect_partial(scores, cuts)
    dur = info["duracion_s"]
    bounds = [0.0] + cuts + [dur]
    audio = audio_analysis(video, out) if info["tiene_audio"] else None
    hit_times = [g["t"] for g in (audio or {}).get("golpes", [])]
    shots = []
    for a, b in zip(bounds, bounds[1:]):
        if b - a < 0.05:
            continue
        inside = [s for (t, s) in scores if a < t < b]
        shots.append({"inicio": round(a, 2), "fin": round(b, 2), "duracion": round(b - a, 2),
                      "cambio_medio": round(statistics.mean(inside), 4) if inside else 0,
                      "golpes": sum(1 for t in hit_times if a <= t < b)})
    moving = [s for (_, s) in scores[1:]]
    data = {
        "video": info,
        "metricas": metrics(info_path),
        "planos": {
            "total": len(shots),
            "cortes": cuts,
            "primer_corte_s": cuts[0] if cuts else None,
            "cortes_por_segundo": round(len(cuts) / dur, 2) if dur else 0,
            "plano_medio_s": round(statistics.mean([s["duracion"] for s in shots]), 2) if shots else dur,
            "plano_mas_largo_s": max((s["duracion"] for s in shots), default=dur),
            "cambios_parciales": partial,
            "cambios_visuales_por_segundo": round((len(cuts) + len(partial)) / dur, 2) if dur else 0,
            "lista": shots,
        },
        "movimiento": {
            "pct_cuadros_con_cambio": round(100 * sum(1 for s in moving if s > 0.003) / len(moving), 1) if moving else 0,
            "pct_cuadros_quietos": round(100 * sum(1 for s in moving if s <= 0.0008) / len(moving), 1) if moving else 0,
            "curva_por_segundo": [round(statistics.mean([s for (t, s) in scores if sec <= t < sec + 1] or [0]), 4)
                                  for sec in range(int(math.ceil(dur)))],
        },
        "audio": audio,
    }
    data["imagenes"] = sheets(video, out, info, shots)
    if info["tiene_audio"] and not args.no_transcribe:
        data["transcripcion"] = transcribe(out, args.lang)
    (out / "analisis.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    write_summary(out, video, data)
    print(out / "resumen.md")


if __name__ == "__main__":
    main()
