import glob
import os
import shutil
import struct
import subprocess
import sys
import time


def find_ffmpeg():
    cands = [os.environ.get("FFMPEG"), shutil.which("ffmpeg")]
    local = os.environ.get("LOCALAPPDATA", "")
    cands += sorted(glob.glob(os.path.join(local, "Microsoft", "WinGet", "Packages",
                                           "Gyan.FFmpeg*", "ffmpeg-*", "bin", "ffmpeg.exe")))
    for c in cands:
        if c and os.path.isfile(c):
            return c
    sys.exit("ffmpeg not found: install it (winget install Gyan.FFmpeg) or set FFMPEG")


def probe(ffmpeg, path):
    """(width, height, seconds) of a file's first video stream, or None."""
    ffprobe = os.path.join(os.path.dirname(ffmpeg), "ffprobe" + (".exe" if ffmpeg.endswith(".exe") else ""))
    try:
        out = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height:format=duration", "-of", "default=nw=1", path],
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    kv = dict(line.split("=", 1) for line in out.split() if "=" in line)
    try:
        return int(kv["width"]), int(kv["height"]), float(kv["duration"])
    except (KeyError, ValueError):
        return None


def movies(game, out, crf, maxrate, only, force=False):
    ffmpeg = find_ffmpeg()
    src = sorted(glob.glob(os.path.join(game, "mov", "*.mpg")))
    if only:
        src = [p for p in src if os.path.splitext(os.path.basename(p))[0] in only]
    if not src:
        sys.exit(f"no mov/*.mpg in {game}")
    os.makedirs(os.path.join(out, "mov"), exist_ok=True)
    rate = int(maxrate.rstrip("kK")) if maxrate[-1:] in "kK" else int(maxrate) // 1000
    before = after = 0
    t0 = time.time()
    for p in src:
        name = os.path.splitext(os.path.basename(p))[0]
        dst = os.path.join(out, "mov", name + ".mp4")
        before += os.path.getsize(p)
        info = probe(ffmpeg, p)
        if not info:
            print(f"[!] {name}: cannot read it, skipped")
            continue
        w, h, secs = info
        done = probe(ffmpeg, dst) if os.path.exists(dst) and not force else None
        if done and abs(done[2] - secs) < 1.0:
            after += os.path.getsize(dst)
            print(f"[=] {name}.mp4 already made")
            continue
        # 512x448 is the PS2's frame with tall pixels: shown 4:3 like the
        # 512x384 ones (the port draws every movie at 4:3)
        sar = "7/6" if (w, h) == (512, 448) else "1/1"
        tmp = dst + ".part.mp4"
        cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", p,
               "-map", "0:v:0", "-map", "0:a:0?",
               "-c:v", "libx264", "-preset", "slow", "-profile:v", "baseline", "-level:v", "3.0",
               "-pix_fmt", "yuv420p", "-crf", str(crf), "-maxrate", f"{rate}k", "-bufsize", f"{2 * rate}k",
               "-r", "30", "-vf", f"setsar={sar}",
               "-c:a", "aac", "-b:a", "96k", "-ar", "48000", "-ac", "2",
               "-movflags", "+faststart", tmp]
        t = time.time()
        r = subprocess.run(cmd)
        if r.returncode != 0 or not probe(ffmpeg, tmp):
            print(f"[!] {name}: ffmpeg failed ({r.returncode})")
            if os.path.exists(tmp):
                os.remove(tmp)
            continue
        os.replace(tmp, dst)
        sz = os.path.getsize(dst)
        after += sz
        print(f"[+] {name}.mp4  {w}x{h}  {secs:6.1f} s  {os.path.getsize(p) / 2**20:6.1f} MB -> "
              f"{sz / 2**20:5.1f} MB  ({time.time() - t:.0f} s)", flush=True)
    print(f"[*] {len(src)} movies: {before / 2**30:.2f} GB -> {after / 2**30:.2f} GB "
          f"in {time.time() - t0:.0f} s")


VLZ4_MAGIC = b"VLZ4"
VLZ4_BLOCK_SIZE = 65536
VLZ4_RAW_FLAG = 0x80000000


def _require_lz4():
    try:
        import lz4.block as lz4b
        return lz4b
    except ImportError:
        sys.exit("Python package 'lz4' is required: run  pip install lz4")


def _find_archives(src_dir):
    files = []
    for rel in ("data/GData.pak", "GData.afs"):
        p = os.path.join(src_dir, rel)
        if os.path.isfile(p):
            files.append((rel, p))
    d2 = os.path.join(src_dir, "data2")
    if os.path.isdir(d2):
        for name in sorted(os.listdir(d2)):
            if name.lower().endswith(".pac"):
                p = os.path.join(d2, name)
                if os.path.isfile(p):
                    files.append((os.path.join("data2", name), p))
    return files


def vlz4_compress_file(src_path, dst_path, level=12, verify=False):
    lz4b = _require_lz4()
    orig_size = os.path.getsize(src_path)
    if orig_size < 16384 or orig_size >= 0xFFFFFFFF:
        if os.path.abspath(src_path) != os.path.abspath(dst_path):
            os.makedirs(os.path.dirname(dst_path), exist_ok=True)
            shutil.copy2(src_path, dst_path)
        return orig_size, orig_size, "skipped (size)"

    with open(src_path, "rb") as f:
        if f.read(4) == VLZ4_MAGIC:
            if os.path.abspath(src_path) != os.path.abspath(dst_path):
                os.makedirs(os.path.dirname(dst_path), exist_ok=True)
                shutil.copy2(src_path, dst_path)
            return orig_size, orig_size, "already VLZ4"

    num_blocks = (orig_size + VLZ4_BLOCK_SIZE - 1) // VLZ4_BLOCK_SIZE
    tbl_offset = 16
    data_offset = tbl_offset + num_blocks * 8
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    tmp_path = dst_path + ".vlz4.tmp"

    blocks_meta = []
    cur_off = data_offset
    with open(src_path, "rb") as fin, open(tmp_path, "wb") as fout:
        fout.write(b"\x00" * data_offset)
        for _ in range(num_blocks):
            raw = fin.read(VLZ4_BLOCK_SIZE)
            if not raw:
                break
            comp = lz4b.compress(raw, mode="high_compression", compression=level, store_size=False)
            if len(comp) + 64 < len(raw):
                if verify:
                    dec = lz4b.decompress(comp, uncompressed_size=len(raw))
                    if dec != raw:
                        raise RuntimeError(f"VLZ4 verify mismatch in {src_path}")
                fout.write(comp)
                blocks_meta.append((cur_off, len(comp)))
                cur_off += len(comp)
            else:
                fout.write(raw)
                blocks_meta.append((cur_off, len(raw) | VLZ4_RAW_FLAG))
                cur_off += len(raw)
        fout.seek(0)
        fout.write(struct.pack("<4sIII", VLZ4_MAGIC, orig_size, VLZ4_BLOCK_SIZE, len(blocks_meta)))
        for off, sz in blocks_meta:
            fout.write(struct.pack("<II", off, sz))

    comp_size = os.path.getsize(tmp_path)
    if comp_size >= orig_size:
        os.remove(tmp_path)
        if os.path.abspath(src_path) != os.path.abspath(dst_path):
            shutil.copy2(src_path, dst_path)
        return orig_size, orig_size, "kept raw (no gain)"

    os.replace(tmp_path, dst_path)
    return orig_size, comp_size, "ok"


def vlz4_decompress_file(src_path, dst_path):
    lz4b = _require_lz4()
    with open(src_path, "rb") as fin:
        hdr = fin.read(16)
        if len(hdr) < 16 or hdr[:4] != VLZ4_MAGIC:
            if os.path.abspath(src_path) != os.path.abspath(dst_path):
                os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
                shutil.copy2(src_path, dst_path)
            return "not VLZ4"
        _, orig_size, blk_sz, num_blks = struct.unpack("<4sIII", hdr)
        tbl = [struct.unpack("<II", fin.read(8)) for _ in range(num_blks)]
        os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
        tmp_path = dst_path + ".raw.tmp"
        written = 0
        with open(tmp_path, "wb") as fout:
            for b, (off, csz_flags) in enumerate(tbl):
                is_raw = (csz_flags & VLZ4_RAW_FLAG) != 0
                csz = csz_flags & ~VLZ4_RAW_FLAG
                exp = min(blk_sz, orig_size - b * blk_sz)
                fin.seek(off)
                data = fin.read(csz)
                raw = data if is_raw else lz4b.decompress(data, uncompressed_size=exp)
                fout.write(raw)
                written += len(raw)
        if written != orig_size:
            os.remove(tmp_path)
            raise RuntimeError(f"size mismatch decompressing {src_path}: {written} != {orig_size}")
    os.replace(tmp_path, dst_path)
    return "ok"


def compress_assets(src_dir, out_dir, level=12, verify=False):
    files = _find_archives(src_dir)
    if not files:
        sys.exit(f"no data/GData.pak or data2/*.pac found in {src_dir}")
    total_before = total_after = 0
    t0 = time.time()
    for rel, src_p in files:
        dst_p = os.path.join(out_dir, rel)
        t = time.time()
        b, a, status = vlz4_compress_file(src_p, dst_p, level=level, verify=verify)
        total_before += b
        total_after += a
        if status == "ok":
            pct = 100.0 * (1.0 - a / b) if b else 0.0
            print(f"[+] {rel:26s} {b / 2**20:7.1f} MB -> {a / 2**20:7.1f} MB  (-{pct:4.1f}%, {time.time() - t:.1f}s)", flush=True)
        else:
            print(f"[=] {rel:26s} {status}", flush=True)
    if os.path.abspath(src_dir) != os.path.abspath(out_dir):
        d2_src = os.path.join(src_dir, "data2")
        d2_dst = os.path.join(out_dir, "data2")
        if os.path.isdir(d2_src):
            os.makedirs(d2_dst, exist_ok=True)
            for name in os.listdir(d2_src):
                p = os.path.join(d2_src, name)
                if os.path.isfile(p) and not name.lower().endswith(".pac"):
                    shutil.copy2(p, os.path.join(d2_dst, name))
    saved = total_before - total_after
    pct = 100.0 * saved / total_before if total_before else 0.0
    print(f"[*] {len(files)} archives: {total_before / 2**20:.1f} MB -> {total_after / 2**20:.1f} MB "
          f"(saved {saved / 2**20:.1f} MB / {pct:.1f}%) in {time.time() - t0:.1f}s")


def decompress_assets(src_dir, out_dir):
    files = _find_archives(src_dir)
    if not files:
        sys.exit(f"no archives found in {src_dir}")
    for rel, src_p in files:
        dst_p = os.path.join(out_dir, rel)
        st = vlz4_decompress_file(src_p, dst_p)
        print(f"[+] {rel:26s} {st}", flush=True)


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "movies":
        crf = int(a[a.index("--crf") + 1]) if "--crf" in a else 21
        maxrate = a[a.index("--maxrate") + 1] if "--maxrate" in a else "1600k"
        only = set(a[a.index("--only") + 1].split(",")) if "--only" in a else None
        movies(a[1], a[2], crf, maxrate, only, "--force" in a)
    elif len(a) >= 2 and a[0] == "compress":
        pos = [x for i, x in enumerate(a[1:]) if not x.startswith("--") and (i == 0 or a[i] != "--level")]
        src_dir = pos[0]
        out_dir = pos[1] if len(pos) >= 2 else src_dir
        level = int(a[a.index("--level") + 1]) if "--level" in a else 12
        compress_assets(src_dir, out_dir, level=level, verify="--verify" in a)
    elif len(a) >= 2 and a[0] == "decompress":
        pos = [x for x in a[1:] if not x.startswith("--")]
        src_dir = pos[0]
        out_dir = pos[1] if len(pos) >= 2 else src_dir
        decompress_assets(src_dir, out_dir)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()