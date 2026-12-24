python muzik.py >/dev/null
I=$(ffmpeg -hide_banner -i ses/karisim_ham.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}')
G=$(python -c "print(round(-15.2-($I),2))"); echo "ham $I kazanc $G"
ffmpeg -v error -y -i ses/karisim_ham.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=false,aresample=48000" -c:a pcm_s24le ses/karisim.wav
ffmpeg -hide_banner -i ses/karisim.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|LRA:|Peak:"
