"use client";
import { useEffect, useState } from "react";
import { Film, Upload, RefreshCw, Play } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function MediaLibraryPage() {
  const { t } = useAdminAuth();
  const [assets, setAssets] = useState<any[] | null>(null);
  const [jobs, setJobs] = useState<any[]>([]);
  const [msg, setMsg] = useState("");

  const load = () =>
    Promise.all([
      apiFetch("/api/v1/media/assets"),
      apiFetch("/api/v1/media/transcode-jobs"),
    ]).then(([a, j]) => {
      setAssets(a || []);
      setJobs(j || []);
    });

  useEffect(() => { load(); }, []);

  const upload = async (file: File) => {
    const fd = new FormData();
    const isPdf = file.type.includes("pdf") || file.name.toLowerCase().endsWith(".pdf");
    fd.append("file", file);
    fd.append("asset_type", isPdf ? "pdf" : "video");
    try {
      const res = await apiFetch("/api/v1/media/assets/upload", { method: "POST", body: fd });
      setMsg(`Uploaded ${res.object_key}`);
      await load();
    } catch (e: any) { setMsg(e.message); }
  };

  const triggerTranscode = async (assetId: string) => {
    try {
      const res = await apiFetch(`/api/v1/media/assets/${assetId}/transcode`, { method: "POST" });
      setMsg(`Queued transcode job ${res.doc_no}`);
      await load();
    } catch (e: any) { setMsg(e.message); }
  };

  const retryJob = async (jobId: string) => {
    await apiFetch(`/api/v1/media/transcode-jobs/${jobId}/retry`, { method: "POST" });
    setMsg("Job re-queued!");
    await load();
  };

  if (!assets) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<Film className="w-5 h-5" />}
        title={t("Media Library")}
        subtitle="MinIO/S3 object storage, MP4/PDF uploads & FFmpeg HLS transcode queue"
        action={
          <label className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer">
            <Upload className="w-4 h-4" /> Upload Asset
            <input type="file" className="hidden" onChange={(e) => e.target.files?.[0] && upload(e.target.files[0])} />
          </label>
        }
      />
      {msg && <div className="rounded-xl bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <Section title={`Media Assets (${assets.length})`} flush>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                <th className="p-3 khmer-safe">{t("Object Key")}</th>
                <th className="p-3 khmer-safe">{t("Type")}</th>
                <th className="p-3 khmer-safe">{t("Provider")}</th>
                <th className="p-3 text-right khmer-safe">{t("Size")}</th>
                <th className="p-3 khmer-safe">{t("HLS Ready")}</th>
                <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {assets.map((a) => (
                <tr key={a.id}>
                  <td className="p-3 font-mono text-xs">{a.raw_object_key}</td>
                  <td className="p-3 uppercase text-xs">{a.asset_type}</td>
                  <td className="p-3 text-xs">{a.provider}</td>
                  <td className="p-3 text-right text-xs">{(a.size_bytes / 1024 / 1024).toFixed(2)} MB</td>
                  <td className="p-3"><Badge tone={a.ready_for_playback ? "success" : "warning"}>{a.ready_for_playback ? "Ready" : "Pending"}</Badge></td>
                  <td className="p-3 text-right">
                    {a.asset_type === "video" && (
                      <button type="button" onClick={() => triggerTranscode(a.id)} className="h-7 px-2.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1">
                        <Play className="w-3 h-3" /> Transcode
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section title={`Transcode Queue (${jobs.length})`} flush>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                <th className="p-3 khmer-safe">{t("Job No.")}</th>
                <th className="p-3 khmer-safe">{t("Asset")}</th>
                <th className="p-3 khmer-safe">{t("Provider")}</th>
                <th className="p-3 khmer-safe">{t("Status")}</th>
                <th className="p-3 khmer-safe">{t("Error")}</th>
                <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {jobs.length === 0 ? (
                <tr><td colSpan={6} className="p-6 text-center text-xs text-fg-muted">No transcode jobs queued yet.</td></tr>
              ) : jobs.map((j) => (
                <tr key={j.id}>
                  <td className="p-3 font-mono text-xs">{j.doc_no}</td>
                  <td className="p-3 font-mono text-xs">{j.raw_object_key}</td>
                  <td className="p-3 text-xs">{j.provider}</td>
                  <td className="p-3"><Badge tone={j.status === "ready" ? "success" : j.status === "failed" ? "danger" : "warning"}>{j.status}</Badge></td>
                  <td className="p-3 text-xs text-danger truncate max-w-[200px]">{j.error_message || "—"}</td>
                  <td className="p-3 text-right">
                    {j.status === "failed" && (
                      <button type="button" onClick={() => retryJob(j.id)} className="h-7 px-2.5 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1">
                        <RefreshCw className="w-3 h-3" /> Retry
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>
    </div>
  );
}
