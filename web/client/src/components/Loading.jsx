import React from "react";

export default function Loading({ label = "İşlem sürüyor..." }) {
  return <div className="loading"><span />{label}</div>;
}
