'use client';

import { useState, useEffect } from 'react';

interface CaptureEntry {
  id: string;
  time: string;
  url: string;
}

export default function UnknownGallery() {
  const [captures, setCaptures] = useState<CaptureEntry[]>([]);
  const [targetDate, setTargetDate] = useState<string>(
    new Date().toISOString().split('T')[0]
  );

  useEffect(() => {
    const fetchUnknowns = async () => {
      try {
        const response = await fetch(`http://localhost:5001/api/unknowns?date=${targetDate}`);
        if (response.ok) {
          const data = await response.json();
          setCaptures(data);
        }
      } catch (error) {
        console.error("System: Failed to fetch unauthorized captures.", error);
      }
    };

    fetchUnknowns();
    const interval = setInterval(fetchUnknowns, 5000);
    return () => clearInterval(interval);
  }, [targetDate]);

  return (
    <div className="bg-neutral-900 p-6 rounded-xl border border-neutral-800 shadow-2xl">
      <div className="flex justify-between items-center mb-6 border-b border-neutral-800 pb-4">
        <h2 className="text-xl font-semibold text-neutral-100 tracking-wide">
          Unauthorized Access <span className="ml-2 text-red-500 font-bold">{captures.length}</span>
        </h2>
        <input
          type="date"
          value={targetDate}
          onChange={(e) => setTargetDate(e.target.value)}
          className="bg-neutral-800 text-neutral-200 border border-neutral-700 rounded-md px-3 py-1.5 focus:outline-none focus:border-red-500 transition-colors"
        />
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-4 max-h-[400px] overflow-y-auto pr-2">
        {captures.length === 0 ? (
          <div className="col-span-full text-neutral-500 text-center py-10">No unauthorized captures for this date.</div>
        ) : (
          captures.map((capture, index) => (
            <div key={index} className="bg-neutral-800 rounded-lg overflow-hidden border border-neutral-700 hover:border-red-500 transition-colors">
              <div className="aspect-video w-full overflow-hidden">
                <img 
                  src={capture.url} 
                  alt={capture.id} 
                  className="w-full h-full object-cover"
                />
              </div>
              <div className="p-3">
                <span className="block font-medium text-red-400">{capture.id}</span>
                <span className="text-sm text-neutral-400 font-mono">{capture.time}</span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}