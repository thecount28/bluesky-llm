import React, {useState} from "react";
import Sidebar from "./components/Sidebar.jsx";
import ChatWindow from "./components/ChatWindow.jsx";
import { fetchProfile } from "./api/apiClient";

export default function App(){
  const [currentSession, setCurrentSession] = useState(null);
  const [sessions, setSessions] = useState([]);

  async function handleLoad(handle){
    if(!handle) return;
    try {
      const data = await fetchProfile(handle);
      const s = { id: data.session_id, title: handle, summary: data.summary };
      setSessions(prev => [s, ...prev]);
      setCurrentSession(s);
    } catch (error) {
      console.error("Error loading profile:", error);
      alert("Error loading profile. Check console for details.");
    }
  }

  return (
    <div className="flex h-screen">
      <Sidebar sessions={sessions} onNewHandle={handleLoad} onSelect={(s)=>setCurrentSession(s)} />
      <div className="flex-1 p-6">
        {currentSession ? (
          <ChatWindow session={currentSession} />
        ) : (
          <div className="text-gray-500 flex items-center justify-center h-full">
            <div className="text-center">
              <h2 className="text-2xl font-bold mb-2">Welcome to Bluesky Local</h2>
              <p>Load a Bluesky handle from the sidebar to start analyzing</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
