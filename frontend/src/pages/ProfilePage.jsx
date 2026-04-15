import { useEffect, useState } from "react";

import api from "../api/client";
import Shell from "../components/Shell";
import { useAuth } from "../context/AuthContext";

function toSkillsArray(value) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

export default function ProfilePage() {
  const { user, refresh } = useAuth();
  const [profile, setProfile] = useState(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [form, setForm] = useState({
    name: "",
    phone_number: "",
    address: "",
    date_of_birth: "",
    profile_picture: "",
    skills: "",
    experience_level: "",
    department: "",
    access_level: "",
  });

  const loadProfile = async () => {
    const { data } = await api.get("/profile");
    setProfile(data);
    setForm({
      name: data.name || "",
      phone_number: data.phone_number || "",
      address: data.address || "",
      date_of_birth: data.date_of_birth || "",
      profile_picture: data.profile_picture || "",
      skills: (data.skills || []).join(", "),
      experience_level: data.experience_level || "",
      department: data.department || "",
      access_level: data.access_level || "",
    });
  };

  useEffect(() => {
    loadProfile();
  }, []);

  const updateField = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const save = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMessage("");
    try {
      const payload = {
        name: form.name,
        phone_number: form.phone_number || null,
        address: form.address || null,
        date_of_birth: form.date_of_birth || null,
        profile_picture: form.profile_picture || null,
      };

      if (user?.role === "agent") {
        payload.skills = toSkillsArray(form.skills);
        payload.experience_level = form.experience_level || null;
      }
      if (user?.role === "admin") {
        payload.department = form.department || null;
        payload.access_level = form.access_level || null;
      }

      const { data } = await api.put("/profile/update", payload);
      setProfile(data);
      setMessage("Profile updated successfully.");
      await refresh();
    } catch {
      setMessage("Failed to update profile.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Shell title="My Profile">
      <section className="panel">
        {profile ? (
          <form className="stack" onSubmit={save}>
            <div className="grid two">
              <label>
                Name
                <input value={form.name} onChange={(e) => updateField("name", e.target.value)} required />
              </label>
              <label>
                Email
                <input value={profile.email} disabled />
              </label>
              <label>
                Phone Number
                <input value={form.phone_number} onChange={(e) => updateField("phone_number", e.target.value)} />
              </label>
              <label>
                Date of Birth
                <input
                  type="date"
                  value={form.date_of_birth || ""}
                  onChange={(e) => updateField("date_of_birth", e.target.value)}
                />
              </label>
              <label>
                Address
                <input value={form.address} onChange={(e) => updateField("address", e.target.value)} />
              </label>
              <label>
                Profile Picture URL
                <input value={form.profile_picture} onChange={(e) => updateField("profile_picture", e.target.value)} />
              </label>
            </div>

            {user?.role === "agent" && (
              <div className="grid two">
                <label>
                  Skills (comma separated)
                  <input value={form.skills} onChange={(e) => updateField("skills", e.target.value)} />
                </label>
                <label>
                  Experience Level
                  <input
                    value={form.experience_level}
                    onChange={(e) => updateField("experience_level", e.target.value)}
                  />
                </label>
              </div>
            )}

            {user?.role === "admin" && (
              <div className="grid two">
                <label>
                  Department
                  <input value={form.department} onChange={(e) => updateField("department", e.target.value)} />
                </label>
                <label>
                  Access Level
                  <input value={form.access_level} onChange={(e) => updateField("access_level", e.target.value)} />
                </label>
              </div>
            )}

            {user?.role === "agent" && (
              <p className="muted">Tickets resolved: {profile.tickets_resolved_count ?? 0}</p>
            )}
            {user?.role === "admin" && <p className="muted">Analytics access enabled for admin users.</p>}

            {message && <p className="muted">{message}</p>}
            <button type="submit" disabled={saving}>{saving ? "Saving..." : "Save profile"}</button>
          </form>
        ) : (
          <p className="muted">Loading profile...</p>
        )}
      </section>
    </Shell>
  );
}
