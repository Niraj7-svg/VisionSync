import VideoFeed from './components/VideoFeed';
import Ledger from './components/Ledger';

export default function Home() {
  return (
    <main className="min-h-screen bg-[#0a0a0a] text-white p-4 md:p-8 font-sans">
      <header className="max-w-7xl mx-auto mb-8 border-b border-neutral-800 pb-4">
        <h1 className="text-3xl font-bold tracking-tight text-neutral-100">
          Trace-M <span className="text-green-500 font-light">Console</span>
        </h1>
        <p className="text-neutral-500 text-sm mt-1">Biometric Logging & Verification System</p>
      </header>

      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Live Feed (Takes up 2/3 of the space on large screens) */}
        <div className="lg:col-span-2">
          <VideoFeed />
        </div>

        {/* Right Column: Ledger (Takes up 1/3 of the space) */}
        <div className="lg:col-span-1">
          <Ledger />
        </div>
      </div>
    </main>
  );
}