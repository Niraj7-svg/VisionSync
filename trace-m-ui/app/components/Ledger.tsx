'use client';

import { useState, useEffect } from 'react';

interface LogEntry {
  name: string;
  timestamp: string;
  date: string;
}

export default function Ledger() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [targetDate, setTargetDate] = useState<string>(
    new Date().toISOString().split('T')[0]
  );

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const response = await fetch(`http://localhost:5001/api/ledger?date=${targetDate}`);
        if (response.ok) {
          const data = await response.json();
          setLogs(data);
        }
      } catch (error) {
        console.error("System: Failed to connect to backend API.", error);
      }
    };

    // Initial fetch
    fetchLogs();

    // Auto-refresh every 5 seconds
    const interval = setInterval(fetchLogs, 5000);
    return () => clearInterval(interval);
  }, [targetDate]);

  return (
    <div className="bg-neutral-900 p-6 rounded-xl border border-neutral-800 shadow-2xl flex flex-col h-[calc(100vh-8rem)]">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl font-semibold text-neutral-100 tracking-wide">Attendance Ledger</h2>
        <input
          type="date"
          value={targetDate}
          onChange={(e) => setTargetDate(e.target.value)}
          className="bg-neutral-800 text-neutral-200 border border-neutral-700 rounded-md px-3 py-1.5 focus:outline-none focus:border-green-500 transition-colors"
        />
      </div>

      <div className="flex-1 overflow-y-auto pr-2 space-y-2">
        {logs.length === 0 ? (
          <div className="text-neutral-500 text-center py-10">No records found for this date.</div>
        ) : (
          logs.map((log, index) => {
            const timeStr = log.timestamp.split(' ')[1] || log.timestamp;
            return (
              <div 
                key={index} 
                className="flex justify-between items-center p-3 rounded-lg bg-neutral-800/50 border border-neutral-800 hover:border-neutral-700 transition-colors"
              >
                <span className="font-medium text-green-400">{log.name}</span>
                <span className="text-sm text-neutral-400 font-mono">{timeStr}</span>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}