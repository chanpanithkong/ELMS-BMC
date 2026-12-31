"use client";
import { useEffect, useRef, useState } from "react";
import Hls from "hls.js";
import { ShieldCheck, AlertCircle } from "lucide-react";

interface HlsPlayerProps {
  src: string;
  title: string;
  provider?: string;
  expiresInSecs?: number;
  resumeSecs?: number;
  onProgress?: (watchedSecs: number, ended: boolean) => void;
}

const SPEEDS = [0.75, 1, 1.25, 1.5, 2];

export function HlsPlayer({
  src,
  title,
  provider = "local_minio",
  expiresInSecs = 900,
  resumeSecs = 0,
  onProgress,
}: HlsPlayerProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const lastEmitRef = useRef<number>(0);
  const [speed, setSpeed] = useState<number>(1);
  const [error, setError] = useState<string>("");
  const [ready, setReady] = useState<boolean>(false);

  useEffect(() => {
    const video = videoRef.current;
    if (!video || !src) return;
    setError("");
    setReady(false);
    lastEmitRef.current = 0;

    let hls: Hls | null = null;

    const handleLoaded = () => {
      setReady(true);
      if (resumeSecs > 0 && video.duration && resumeSecs < video.duration - 2) {
        try {
          video.currentTime = resumeSecs;
        } catch {
          /* ignore seek errors before buffered */
        }
      }
      video.playbackRate = speed;
    };

    video.addEventListener("loadedmetadata", handleLoaded);

    if (Hls.isSupported()) {
      hls = new Hls({
        enableWorker: true,
        lowLatencyMode: false,
      });
      hls.loadSource(src);
      hls.attachMedia(video);
      hls.on(Hls.Events.ERROR, (_evt, data) => {
        if (data.fatal) {
          if (data.type === Hls.ErrorTypes.NETWORK_ERROR) {
            hls?.startLoad();
          } else if (data.type === Hls.ErrorTypes.MEDIA_ERROR) {
            hls?.recoverMediaError();
          } else {
            setError("Playback stream could not be loaded.");
          }
        }
      });
    } else if (video.canPlayType("application/vnd.apple.mpegurl")) {
      video.src = src;
    } else {
      setError("HLS video streaming is not supported in this browser.");
    }

    return () => {
      video.removeEventListener("loadedmetadata", handleLoaded);
      if (hls) {
        hls.destroy();
      }
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [src]);

  useEffect(() => {
    if (videoRef.current) {
      videoRef.current.playbackRate = speed;
    }
  }, [speed]);

  const emitProgress = (ended: boolean) => {
    const video = videoRef.current;
    if (!video || !onProgress) return;
    const secs = Math.floor(ended && video.duration ? video.duration : video.currentTime || 0);
    onProgress(secs, ended);
  };

  const handleTimeUpdate = () => {
    const video = videoRef.current;
    if (!video || !onProgress) return;
    const nowSec = Math.floor(video.currentTime || 0);
    if (nowSec > 0 && Math.abs(nowSec - lastEmitRef.current) >= 10) {
      lastEmitRef.current = nowSec;
      emitProgress(false);
    }
  };

  return (
    <div className="rounded-2xl overflow-hidden border border-border bg-slate-950 text-white">
      <div className="relative aspect-video bg-black">
        <video
          ref={videoRef}
          controls
          playsInline
          crossOrigin="anonymous"
          aria-label={title}
          onTimeUpdate={handleTimeUpdate}
          onPause={() => emitProgress(false)}
          onEnded={() => emitProgress(true)}
          className="w-full h-full object-contain"
        />
        {error && (
          <div className="absolute inset-0 bg-slate-950/90 flex flex-col items-center justify-center p-4 text-center gap-2">
            <AlertCircle className="w-8 h-8 text-rose-400" />
            <div className="text-sm font-medium text-rose-200">{error}</div>
          </div>
        )}
      </div>

      <div className="px-4 py-2.5 bg-slate-900/90 border-t border-white/10 flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex items-center gap-2 text-slate-300 min-w-0">
          <ShieldCheck className="w-4 h-4 text-emerald-400 shrink-0" />
          <span className="truncate font-medium">
            {ready ? "HLS Live" : "Connecting"} · {provider} · TTL {expiresInSecs}s
          </span>
        </div>

        <div className="flex items-center gap-1">
          {SPEEDS.map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => setSpeed(s)}
              className={`px-2 py-0.5 rounded-md font-semibold tabular-nums transition ${
                speed === s
                  ? "bg-sky-500 text-slate-950"
                  : "bg-white/10 text-slate-300 hover:bg-white/20"
              }`}
            >
              {s}x
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
