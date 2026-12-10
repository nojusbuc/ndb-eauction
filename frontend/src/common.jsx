// Small pieces used on several pages.
import { useEffect, useState } from "react";
import { Tag } from "antd";

// Time left until endAt: "2d 4h", "3h 12m", "25m", or a "9:41" countdown in the last 10 minutes.
// Re-renders every second so the countdown ticks.
export function TimeLeft({ endAt }) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);

  const seconds = Math.floor((new Date(endAt) - now) / 1000);
  if (seconds <= 0) return <Tag>Ended</Tag>;

  const d = Math.floor(seconds / 86400);
  const h = Math.floor((seconds % 86400) / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  if (seconds < 600) return <Tag color="red">{m}:{String(s).padStart(2, "0")}</Tag>;
  if (d > 0) return `${d}d ${h}h`;
  if (h > 0) return `${h}h ${m}m`;
  return `${m}m`;
}

// Auction and order statuses, each with its own color
const STATUS_COLORS = {
  active: "green",
  ended: "default",
  cancelled: "red",
  pending: "orange",
  paid: "blue",
  completed: "green",
};

export function StatusTag({ status }) {
  return <Tag color={STATUS_COLORS[status]}>{status}</Tag>;
}
