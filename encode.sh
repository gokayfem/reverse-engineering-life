#!/bin/bash
set -euo pipefail
./movie 1920 "$1" "$2" | ffmpeg -y -v error -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 24 -i pipe:0 -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=nv12' -c:v h264_videotoolbox -b:v 24000000 -maxrate 37000000 -g 48 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 24000 -an "$3.partial.mp4"
n=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$3.partial.mp4")
[[ "$n" == "$(($2-$1))" ]]
mv "$3.partial.mp4" "$3.mp4"
