// These six milestones belong entirely to startup. Stop at the end of
// engine initialization, before the visitor's first playable tick.
using System;
using System.IO;
using System.Text;

namespace Regia.PalaceLoading
{
    enum Step { Start, Engine, Hill, Buildings, Streets, FirstView }

    sealed class Progress
    {
        public Step Stage { get; private set; }
        public bool Ended { get; private set; }
        public bool Attached { get; private set; }
        readonly string ticket;
        readonly string pulse;
        double? packedViewAt;
        const double FinalTicketGrace = 5.0;

        public Progress(string token)
        {
            if (String.IsNullOrWhiteSpace(token)) throw new ArgumentException("Missing launch token");
            ticket = "-PalaceLoad=" + token;
            pulse = token + " ";
        }

        // The shipping shortcut writes one complete record per milestone.
        // Catch up after a slow first poll. Reject old or incomplete writes.
        public void ReadPulse(string line, double seconds)
        {
            if (Ended || line.Length != pulse.Length + 1 || !line.StartsWith(pulse, StringComparison.Ordinal)) return;
            int step = line[pulse.Length] - '0';
            if (step < 1 || step > 6) return;
            Attached = true;
            if (step == 6) Ended = true;
            else
            {
                // Polling rereads the same record. Only the first valid
                // packaged map-load ticket starts the final grace period.
                if (step == (int)Step.FirstView && !packedViewAt.HasValue) packedViewAt = seconds;
                Reach((Step)step);
            }
        }

        void Reach(Step step)
        {
            if (step > Stage) Stage = step;
        }

        public void Read(string line)
        {
            if (Ended) return;
            if (!Attached)
            {
                if (!(line.Contains("LogInit: Command Line:") || line.Contains("Metadata set : commandline="))
                    || !line.Contains(ticket)) return;
                Attached = true;
                Reach(Step.Engine);
                return;
            }
            // Close even if the visitor message is delayed. Keep that message
            // as a fallback for builds that suppress initialization timings.
            if (line.Contains("LogInit: Display: Engine is initialized. Leaving FEngineLoop::Init()")
                || line.Contains("LogLoad: (Engine Initialization) Total time:")
                || line.Contains("LogTemp: Display: REGIA visitor at ")
                || line.Contains("LogCore: Engine exit requested") || line.Contains("LogExit: Exiting")
                || line.Contains("Fatal error:") || line.Contains("LogExit: Preparing to exit"))
            {
                Ended = true;
                return;
            }
            if (line.Contains("LogLoad: LoadMap: /Game/OldCity/FirstHill")) Reach(Step.Hill);
            else if (line.Contains("LogLoad: Game class is 'DistrictMode'")) Reach(Step.Buildings);
            else if (line.Contains("LogWorld: Bringing World /Game/OldCity/FirstHill.")) Reach(Step.Streets);
            else if (line.Contains("LogLoad: Took ") && line.Contains("LoadMap(/Game/OldCity/FirstHill)"))
                Reach(Step.FirstView);
        }

        public bool Finished(double seconds)
        {
            return Ended || seconds >= (Attached ? 600 : 20) ||
                (packedViewAt.HasValue && seconds - packedViewAt.Value >= FinalTicketGrace);
        }
    }

    // Never open a writer or hold the previous session's log across rotation.
    // Wait for our own command line. A stale Regia.log can already say "visitor".
    sealed class LogTail
    {
        readonly string file;
        long position;
        string partial = "";
        public LogTail(string path) { file = path; }

        public void PollPulse(Progress state, double seconds)
        {
            if (state.Ended) return;
            try
            {
                using (var stream = new FileStream(file, FileMode.Open, FileAccess.Read,
                    FileShare.ReadWrite | FileShare.Delete))
                {
                    byte[] bytes = new byte[35];
                    int count = stream.Read(bytes, 0, bytes.Length);
                    if (count == 34) state.ReadPulse(Encoding.ASCII.GetString(bytes, 0, count), seconds);
                }
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }

        public void Poll(Progress state)
        {
            if (state.Ended) return;
            try
            {
                using (var stream = new FileStream(file, FileMode.Open, FileAccess.Read,
                    FileShare.ReadWrite | FileShare.Delete))
                {
                    if (!state.Attached) { position = 0; partial = ""; }
                    if (stream.Length <= position) return;
                    stream.Position = position;
                    // Bound I/O per poll, including an old log left in place.
                    int limit = state.Attached ? 131072 : 65536;
                    byte[] bytes = new byte[Math.Min(stream.Length - position, limit)];
                    int n = stream.Read(bytes, 0, bytes.Length);
                    position += n;
                    // All markers are ASCII. Ignore the rest of translated log text.
                    string block = partial + Encoding.ASCII.GetString(bytes, 0, n);
                    int start = 0, end;
                    while ((end = block.IndexOf('\n', start)) >= 0)
                    {
                        state.Read(block.Substring(start, end - start));
                        if (state.Ended) return;
                        start = end + 1;
                    }
                    partial = block.Length - start < 32768 ? block.Substring(start) : "";
                }
            }
            catch (IOException) { } // The engine may still be opening or rotating the log.
            catch (UnauthorizedAccessException) { }
        }
    }
}
