#!/bin/bash
set -euo pipefail
: > timeline.txt
for n in 01 02 03 04 05 06 07 08 09 10; do
 f="parts/part-$n.mp4"
 [[ $(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$f") == 1440 ]] || exit 1
 echo "file '$f'" >> timeline.txt
done
ffmpeg -nostdin -hide_banner -loglevel error -y -f concat -safe 0 -i timeline.txt -i ascension.wav -f ffmetadata -i markers.ffmeta -map 0:v -map 1:a -map_chapters 2 -map_metadata 2 -c:v copy -video_track_timescale 24000 -c:a aac -b:a 256k -movflags +faststart release/life/reverse-engineering-life-10min.tmp.mp4
mv release/life/reverse-engineering-life-10min{.tmp,}.mp4
