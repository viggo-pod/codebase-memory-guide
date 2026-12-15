import React from "react";

export function DashboardActions({ isAdmin }: { isAdmin: boolean }) {
  const handleLogoClick = () => {
    window.scrollTo(0, 0);
  };

  const handleSubmitOrder = async () => {
    const res = await fetch("/api/orders", { method: "POST" });
    if (!res.ok) {
      throw new Error(`Order failed: ${res.status}`);
    }
    return res.json();
  };

  const handleBrokenDelete = async () => {
    try {
      await fetch("/api/orders/1", { method: "DELETE" });
    } catch (_err) {}
  };

  return (
    <div className="actions-bar">
      <button type="button" disabled>Disabled Action</button>
      {isAdmin && <button type="button">Admin Panel</button>}
      <button type="button">Static Info</button>
      <i className="logo-icon" onClick={handleLogoClick} />
      <img src="/assets/cta.png" alt="Submit Order" onClick={handleSubmitOrder} />
      <a href="/orders" onClick={handleBrokenDelete}>Broken Delete</a>
    </div>
  );
}
