#!/bin/bash
set -euo pipefail

# Hold Rain Rings for the first half-second. Keep the original scene clock,
# audio, chapter boundaries and the length of every requested frame range.
start=$1
end=$2
stem=$3
frames() {
    local from=$start until=$end
    if (( from < 12 )); then
        if (( until > 12 )); then until=12; fi
        ffmpeg -nostdin -v error -framerate 24 -loop 1 -i cover/opening.png \
            -frames:v "$((until - from))" -f rawvideo -pix_fmt bgra pipe:1
        from=$until
    fi
    if (( from < end )); then
        ./movie 1920 "$from" "$end"
    fi
}
frames | ffmpeg -y -v error -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 24 -i pipe:0 \
    -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=nv12' \
    -c:v h264_videotoolbox -b:v 24000000 -maxrate 37000000 -g 48 -profile:v high \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 24000 \
    -an "$stem.partial.mp4"
n=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$stem.partial.mp4")
[[ "$n" == "$((end - start))" ]]
mv "$stem.partial.mp4" "$stem.mp4"
