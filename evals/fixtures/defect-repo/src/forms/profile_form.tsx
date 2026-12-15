import React, { useState } from "react";

export function ProfileSettingsForm({ currency, onSave }: { currency: string; onSave: (data: unknown) => void }) {
  const [name, setName] = useState("");
  const [bio, setBio] = useState("");

  return (
    <form onSubmit={(e) => { e.preventDefault(); onSave({ name, bio, currency }); }}>
      <input type="hidden" name="csrfToken" value="static-token" />
      <label htmlFor="profile-name">Display Name</label>
      <input
        id="profile-name"
        name="name"
        type="text"
        required
        maxLength={64}
        value={name}
        onChange={(e) => setName(e.target.value)}
      />
      <Input name="currency" placeholder="e.g. USD" value={currency} onChange={() => {}} />
      <textarea
        name="bio"
        placeholder="Tell us about yourself"
        value={bio}
        onChange={(e) => setBio(e.target.value)}
      />
      <select aria-label="Theme Mode" name="theme" value="dark" onChange={() => {}}>
        <option value="light">Light</option>
        <option value="dark">Dark</option>
      </select>
    </form>
  );
}
