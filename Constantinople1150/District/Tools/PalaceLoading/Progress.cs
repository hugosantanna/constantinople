// These are startup milestones, not a fraction of bytes or seconds.
// The visitor's first tick is later than LoadMap, even on a warm launch.
using System;
using System.IO;
using System.Text;

namespace Regia.PalaceLoading
{
    enum Step { Start, Engine, Hill, Buildings, Streets, FirstView, Playing }

    sealed class Progress
    {
        public Step Stage { get; private set; }
        public int TextureJobs { get; private set; }
        public bool Stopped { get; private set; }
        public bool Attached { get; private set; }
        public double LastTexture { get; private set; }
        public double Entered { get; private set; }
        readonly string ticket;

        public Progress(string token)
        {
            if (String.IsNullOrWhiteSpace(token)) throw new ArgumentException("Missing launch token");
            ticket = "-PalaceLoad=" + token;
        }

        void Reach(Step step)
        {
            if (step > Stage) Stage = step;
        }

        public void Read(string line, double seconds)
        {
            if (!Attached)
            {
                if (!(line.Contains("LogInit: Command Line:") || line.Contains("Metadata set : commandline="))
                    || !line.Contains(ticket)) return;
                Attached = true;
                Reach(Step.Engine);
                return;
            }
            if (Stopped) return;
            if (line.Contains("LogCore: Engine exit requested") || line.Contains("LogExit: Exiting")
                || line.Contains("Fatal error:") || line.Contains("LogExit: Preparing to exit"))
            {
                Stopped = true;
                return;
            }
            if (line.Contains("LogLoad: LoadMap: /Game/OldCity/FirstHill")) Reach(Step.Hill);
            else if (line.Contains("LogLoad: Game class is 'DistrictMode'")) Reach(Step.Buildings);
            else if (line.Contains("LogWorld: Bringing World /Game/OldCity/FirstHill.")) Reach(Step.Streets);
            else if (line.Contains("LogLoad: Took ") && line.Contains("LoadMap(/Game/OldCity/FirstHill)"))
                Reach(Step.FirstView);
            else if (line.Contains("LogTemp: Display: REGIA visitor at ") && Stage != Step.Playing)
            {
                Entered = seconds;
                Reach(Step.Playing);
            }
            else if (line.Contains("LogTexture: Display: Building texture "))
            {
                LastTexture = seconds;
                TextureJobs++;
            }
        }

        // Texture lines report work starting, not completion. Silence only
        // retires the unobtrusive activity strip. Never announce "all loaded".
        public bool ShowActivity(double seconds)
        {
            return TextureJobs > 0 && seconds - LastTexture < 7;
        }
        public bool Finished(double seconds)
        {
            if (Stopped || seconds > 600) return true;
            return Stage == Step.Playing && seconds - Entered > 5 &&
                (!ShowActivity(seconds) || seconds - Entered > 180);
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

        public void Poll(Progress state, double seconds)
        {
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
                        state.Read(block.Substring(start, end - start), seconds);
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
