// frontend/src/components/Sidebar.jsx
import React, { useState } from "react";

export default function Sidebar({ sessions = [], onNewHandle, onSelect }) {
  const [handle, setHandle] = useState("");

  function handleSubmit() {
    if (handle.trim()) {
      onNewHandle(handle.trim());
      setHandle("");
    }
  }

  return (
    <div className="w-80 bg-white border-r p-4 flex flex-col">
      <h2 className="font-bold mb-4 text-lg">Bluesky Profiles</h2>
      <div className="flex gap-2 mb-4">
        <input
          className="flex-1 border p-2 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="aamras.bsky.social"
          value={handle}
          onChange={(e) => setHandle(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
        />
        <button
          className="bg-blue-600 text-white px-3 rounded hover:bg-blue-700 transition-colors"
          onClick={handleSubmit}
        >
          Load
        </button>
      </div>
      <div className="flex-1 overflow-auto">
        {sessions.length === 0 ? (
          <div className="text-gray-400 text-sm text-center py-8">
            No profiles loaded yet
          </div>
        ) : (
          sessions.map((s) => {
            // ensure summary is a string
            const safeSummary =
              typeof s.summary === "string"
                ? s.summary.slice(0, 80) + "..."
                : "No summary available";

            return (
              <div
                key={s.id}
                onClick={() => onSelect(s)}
                className="p-3 border-b hover:bg-slate-50 cursor-pointer transition-colors"
              >
                <div className="font-medium text-sm">{s.title}</div>
                <div className="text-xs text-gray-500 mt-1">{safeSummary}</div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
