export default function VideoFeed() {
  return (
    <div className="bg-neutral-900 p-6 rounded-xl border border-neutral-800 shadow-2xl">
      <h2 className="text-xl font-semibold mb-4 text-neutral-100 tracking-wide">
        <span className="inline-block w-2 h-2 rounded-full bg-red-500 animate-pulse mr-2"></span>
        Live Security Feed
      </h2>
      <div className="w-full aspect-video bg-black rounded-lg overflow-hidden border border-neutral-800">
        <img
          // This points directly to your Flask engine port
          src="http://127.0.0.1:5001/video_feed"
          alt="Trace-M Camera Feed"
          className="w-full h-full object-cover"
        />
      </div>
    </div>
  );
}