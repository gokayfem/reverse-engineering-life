#!/bin/bash
set -euo pipefail
for w in 3840 1920 960 640 320; do
    ffmpeg -v error -y -f rawvideo -video_size 7680x4320 -pixel_format rgba -i pond.rgba -vf "format=gbrp,scale=${w}:-2:flags=lanczos+accurate_rnd+full_chroma_int:param0=2,format=rgb24,setsar=1" -frames:v 1 -color_primaries bt709 -color_trc iec61966-2-1 -colorspace rgb -pred mixed -compression_level 6 "render-$w.png"
    ffmpeg -v error -y -i "render-$w.png" -frames:v 1 -pix_fmt rgb24 -f image2pipe -vcodec ppm pipe:1 | /opt/homebrew/opt/jpeg-turbo/bin/cjpeg -quality 97 -sample 1x1 -optimize -progressive -outfile "render-$w.jpg"
done
ffmpeg -v error -y -i render-3840.png -vf 'crop=832:470:895:143' -frames:v 1 inspect-type.png
ffmpeg -v error -y -i render-3840.png -vf 'crop=828:490:1990:445' -frames:v 1 inspect-rings.png
ffmpeg -v error -y -i render-3840.png -frames:v 1 -pix_fmt rgb24 -f image2pipe -vcodec ppm pipe:1 | /opt/homebrew/opt/jpeg-turbo/bin/cjpeg -quality 95 -sample 1x1 -optimize -progressive -outfile pond-4k.jpg
ls -lh render-* pond-4k.jpg
