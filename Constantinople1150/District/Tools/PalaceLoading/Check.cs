// Build as a separate console entry point. No game is started.
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Text;

namespace Regia.PalaceLoading
{
    static class Check
    {
        const string Key = "test-session";
        const string Command = "LogInit: Command Line: /Game/OldCity/FirstHill -game -PalaceLoad=" + Key;
        const string Map = "LogLoad: LoadMap: /Game/OldCity/FirstHill?Name=Player";
        const string Visit = "LogTemp: Display: REGIA visitor at X=1 Y=2 Z=3";
        const string Texture = "LogTexture: Display: Building texture TwoD: /Game/Surfaces/A";

        static void Expect(bool ok, string message)
        {
            if (!ok) throw new InvalidOperationException(message);
        }

        static void LogChecks(string folder)
        {
            var state = new Progress(Key);
            string path = Path.Combine(folder, "tail-" + Guid.NewGuid().ToString("N") + ".log");
            var tail = new LogTail(path);
            try
            {
                tail.Poll(state, 0);
                File.WriteAllText(path, Command.Replace(Key, "old") + "\n" + Map + "\n" + Visit + "\n");
                tail.Poll(state, 1);
                Expect(!state.Attached && state.Stage == Step.Start, "Missing or stale session");
                File.WriteAllText(path, Command + "\r\n" + Map.Substring(0, 11));
                tail.Poll(state, 2);
                Expect(state.Stage == Step.Engine, "Partial line");
                File.AppendAllText(path, Map.Substring(11) + "\r\n" + Texture + "\r\n");
                tail.Poll(state, 3);
                tail.Poll(state, 4);
                Expect(state.Stage == Step.Hill && state.TextureJobs == 1, "Duplicate texture or missing map");
                File.AppendAllText(path, "LogLoad: Took 9 seconds to LoadMap(/Game/OldCity/FirstHill)\n" + Map + "\n");
                tail.Poll(state, 5);
                Expect(state.Stage == Step.FirstView && !state.Finished(6), "Early readiness or backward stage");
                File.AppendAllText(path, Visit + "\n");
                tail.Poll(state, 7);
                Expect(state.Stage == Step.Playing && !state.Finished(8) && state.Finished(13), "Warm handoff");
                state.Read(Texture, 10);
                Expect(!state.Finished(13) && state.Finished(18), "Texture handoff");
                var cancelled = new Progress(Key);
                cancelled.Read(Command, 0);
                cancelled.Read("LogCore: Engine exit requested (reason: Window closed during preload)", 1);
                cancelled.Read(Visit, 2);
                Expect(cancelled.Finished(2) && cancelled.Stage != Step.Playing, "Cancelled run");
                var warm = new Progress(Key);
                warm.Read(Command, 0);
                warm.Read(Visit, 1);
                Expect(warm.Stage == Step.Playing && warm.Finished(7), "Cached run without texture work");
                Expect(new Progress(Key).Finished(601), "Log unavailable watchdog");
                Console.WriteLine("PASS | stale log, split writes, monotonic steps, activity, cached start, cancellation, timeout");
            }
            finally { if (File.Exists(path)) File.Delete(path); }
        }

        static void Replay(string folder, string path, bool success)
        {
            var p = new Progress(Key);
            var stages = new bool[7];
            string temporary = Path.Combine(folder, "replay-" + Guid.NewGuid().ToString("N") + ".log");
            var tail = new LogTail(temporary);
            var state = new Progress(Key);
            int n = 0, first = 0, textures = 0;
            try
            {
                using (var file = new FileStream(temporary, FileMode.CreateNew, FileAccess.Write, FileShare.ReadWrite))
                using (var writer = new StreamWriter(file, Encoding.UTF8))
                {
                    foreach (var original in File.ReadLines(path))
                    {
                        // Supply only the per-launch marker absent in historical logs.
                        string line = original;
                        bool command = line.Contains("LogInit: Command Line:") || line.Contains("Metadata set : commandline=");
                        if (command) line += " -PalaceLoad=" + Key;
                        writer.WriteLine(line);
                        p.Read(line, ++n);
                        if (!p.Stopped && line.Contains("LogTexture: Display: Building texture ")) textures++;
                        stages[(int)p.Stage] = true;
                        if (p.Stage == Step.Playing && first == 0) first = n;
                        if (n % 47 == 0 || command || n == first || p.Stopped && !state.Stopped)
                        {
                            writer.Flush();
                            tail.Poll(state, n);
                            Expect(state.Stage == p.Stage && state.Stopped == p.Stopped, "Live log diverged at " + n);
                        }
                    }
                }
                tail.Poll(state, n);
                Expect(state.TextureJobs == textures && state.Stopped == p.Stopped, "Lost texture or exit message");
            }
            finally { if (File.Exists(temporary)) File.Delete(temporary); }
            Expect(p.Attached && ((first > 0) == success), "Unexpected readiness in " + path);
            if (success) Expect(Array.TrueForAll(stages, b => b), "Missing stage");
            else Expect(p.Stopped, "Missing exit");
            Console.WriteLine("PASS | {0} | visitor line {1} | texture starts {2}", Path.GetFileName(path), first, p.TextureJobs);
        }

        static void Draw(string folder, Card card, Progress p, double seconds, string name, float scale)
        {
            Size size = p.Stage == Step.Playing ? Card.Strip : Card.Full;
            using (var image = new Bitmap((int)Math.Ceiling(size.Width * scale), (int)Math.Ceiling(size.Height * scale)))
            {
                using (Graphics g = Graphics.FromImage(image)) card.Paint(g, p, seconds, scale);
                image.Save(Path.Combine(folder, name + ".png"), ImageFormat.Png);
            }
        }

        static void Review(string directory, string folder, string route)
        {
            var start = new Launch(directory, route);
            Expect(start.Game.Arguments.EndsWith("-PalaceLoad=" + start.Token), "Missing token");
            Expect(start.Log.EndsWith(@"editor-" + route + @"\Saved\Logs\Regia.log"), "Wrong profile");
            foreach (bool pt in new [] {false, true})
            using (var card = new Card(route, pt, start.Palace))
            {
                string id = route + (pt ? "-pt" : "-en");
                var p = new Progress(Key);
                p.Read(Command, 1);
                p.Read(Map, 18);
                p.Read("LogLoad: Game class is 'DistrictMode'", 39);
                Draw(folder, card, p, 43, id, pt ? 1.25f : 1f);
                if (route != "Descent") continue;
                p.Read("LogWorld: Bringing World /Game/OldCity/FirstHill.FirstHill up for play", 50);
                p.Read("LogLoad: Took 45.86 seconds to LoadMap(/Game/OldCity/FirstHill)", 64);
                for (int i = 0; i < 21; i++) p.Read(Texture, 68);
                Draw(folder, card, p, 71, id + "-view", 1);
                p.Read(Visit, 77);
                Draw(folder, card, p, 78, id + "-ready", 1);
                p.Read(Texture, 84);
                Draw(folder, card, p, 85, id + "-activity", 1);
            }
            Console.WriteLine("PASS | " + route + " | shortcut settings and English/Portuguese paint");
        }

        public static int Main(string[] args)
        {
            string root = AppDomain.CurrentDomain.BaseDirectory;
            string qa = Path.Combine(root, "Check");
            Directory.CreateDirectory(qa);
            LogChecks(qa);
            if (args.Length > 0 && args[0] != "-") Replay(qa, args[0], true);
            if (args.Length > 1 && args[1] != "-") Replay(qa, args[1], false);
            foreach (var route in new [] {"Descent", "Sanctuary", "Tribunal"}) Review(root, qa, route);
            return 0;
        }
    }
}
