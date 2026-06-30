import React from "react";
import { useEffect, useState } from "react";

import { getHealthStatus } from "../api/system.js";

export default function SystemStatusBadge() {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    let mounted = true;
    getHealthStatus()
      .then((data) => {
        if (mounted) setHealth(data);
      })
      .catch(() => {
        if (mounted) setHealth({ status: "offline" });
      });
    return () => {
      mounted = false;
    };
  }, []);

  if (!health) return null;
  if (health.status === "offline") return <span className="status-badge warning">API kapalı</span>;
  if (health.database?.mode === "memory") return <span className="status-badge warning">Demo modu: veriler geçici</span>;
  if (health.ai?.configured === false) return <span className="status-badge muted">AI anahtarı yok</span>;
  return <span className="status-badge success">Sistem hazır</span>;
}
