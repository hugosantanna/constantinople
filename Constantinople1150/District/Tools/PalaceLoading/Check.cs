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
        const string Initialized = "LogInit: Display: Engine is initialized. Leaving FEngineLoop::Init()";

        static void Expect(bool ok, string message)
        {
            if (!ok) throw new InvalidOperationException(message);
        }

        static void OrderChecks()
        {
            Expect(CardOrder.Flags == 0x13, "Window order must preserve focus, size and position");
            Expect(!CardOrder.Change(false, false, false).HasValue &&
                !CardOrder.Change(true, true, false).HasValue, "Redundant window order changes");
            Expect(CardOrder.Change(false, true, false) == new IntPtr(-1), "Show over own game");
            Expect(CardOrder.Change(true, false, false) == new IntPtr(1), "Leave other apps uncovered");
            Expect(CardOrder.Change(true, false, true) == new IntPtr(-2), "Allow switching to the card");
            Expect(CardOrder.CanCover("UnrealWindow", IntPtr.Zero), "Unowned game viewport");
            Expect(!CardOrder.CanCover("UnrealWindow", new IntPtr(42)), "Owned Slate window");
            Expect(!CardOrder.CanCover("#32770", IntPtr.Zero) &&
                !CardOrder.CanCover("#32770", new IntPtr(42)), "Keep native dialogs visible");
            Expect(!CardOrder.CanCover("", IntPtr.Zero) && !CardOrder.CanCover("Splash", IntPtr.Zero),
                "Unexpected foreground window");
            Expect(CardOrder.Change(true, CardOrder.CanCover("#32770", IntPtr.Zero), false) == new IntPtr(1),
                "Demote immediately when a game dialog replaces the viewport");
            Console.WriteLine("PASS | non-activating window order, native dialogs and owned windows (offline)");
        }

        static void LogChecks(string folder)
        {
            var state = new Progress(Key);
            string path = Path.Combine(folder, "tail-" + Guid.NewGuid().ToString("N") + ".log");
            var tail = new LogTail(path);
            try
            {
                tail.Poll(state);
                File.WriteAllText(path, Command.Replace(Key, "old") + "\n" + Map + "\n" + Visit + "\n");
                tail.Poll(state);
                Expect(!state.Attached && state.Stage == Step.Start, "Missing or stale session");
                File.WriteAllText(path, Command + "\r\n" + Map.Substring(0, 11));
                tail.Poll(state);
                Expect(state.Stage == Step.Engine, "Partial line");
                File.AppendAllText(path, Map.Substring(11) + "\r\n" + Texture + "\r\n");
                tail.Poll(state);
                tail.Poll(state);
                Expect(state.Stage == Step.Hill && !state.Ended, "Missing map");
                File.AppendAllText(path, "LogLoad: Took 9 seconds to LoadMap(/Game/OldCity/FirstHill)\n" + Map + "\n");
                tail.Poll(state);
                Expect(state.Stage == Step.FirstView && !state.Finished(6), "Early readiness or backward stage");
                File.AppendAllText(path, Initialized + "\n");
                tail.Poll(state);
                Expect(state.Ended && state.Finished(7), "Still visible after initialization");
                File.AppendAllText(path, Visit + "\n" + Texture + "\n" + Map + "\n");
                tail.Poll(state);
                Expect(state.Finished(8), "In-game events reopened startup");
                var cancelled = new Progress(Key);
                cancelled.Read(Command);
                cancelled.Read("LogCore: Engine exit requested (reason: Window closed during preload)");
                cancelled.Read(Visit);
                Expect(cancelled.Finished(2) && cancelled.Stage == Step.Engine, "Cancelled run");
                var warm = new Progress(Key);
                warm.Read(Command);
                Expect(warm.Finished(601) && !warm.Finished(21), "Attached watchdog");
                warm.Read(Visit);
                Expect(warm.Ended && warm.Finished(1), "Cached run without timing records");
                var editor = new Progress(Key);
                editor.Read(Command);
                editor.Read("LogLoad: Took 9 seconds to LoadMap(/Game/OldCity/FirstHill)");
                Expect(editor.Stage == Step.FirstView && !editor.Finished(10) &&
                    !editor.Finished(599.9) && editor.Finished(600), "Editor first-view watchdog");
                var missing = new Progress(Key);
                Expect(!missing.Finished(19.9) && missing.Finished(20), "Log unavailable watchdog");
                Console.WriteLine("PASS | stale log, split writes, monotonic steps, early close, cached start, cancellation, timeout");
            }
            finally { if (File.Exists(path)) File.Delete(path); }
        }

        static void Replay(string folder, string path, bool success)
        {
            var p = new Progress(Key);
            var stages = new bool[Enum.GetValues(typeof(Step)).Length];
            string temporary = Path.Combine(folder, "replay-" + Guid.NewGuid().ToString("N") + ".log");
            var tail = new LogTail(temporary);
            var state = new Progress(Key);
            int n = 0, closed = 0, first = 0, visitor = 0;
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
                        n++;
                        p.Read(line);
                        if (p.Ended && closed == 0) closed = n;
                        stages[(int)p.Stage] = true;
                        if (line.Contains(Initialized) && first == 0) first = n;
                        if (line.Contains("REGIA visitor at ") && visitor == 0) visitor = n;
                        if (n % 47 == 0 || command || n == first || n == closed || n == visitor)
                        {
                            writer.Flush();
                            tail.Poll(state);
                            Expect(state.Stage == p.Stage && state.Ended == p.Ended, "Live log diverged at " + n);
                        }
                    }
                }
                tail.Poll(state);
                Expect(state.Ended && p.Ended, "Missing startup or exit message");
            }
            finally { if (File.Exists(temporary)) File.Delete(temporary); }
            Expect(p.Attached && ((visitor > 0) == success), "Unexpected readiness in " + path);
            if (success)
            {
                Expect(Array.TrueForAll(stages, b => b), "Missing stage");
                Expect(closed <= visitor && (first == 0 || closed <= first), "Still present after startup");
            }
            Console.WriteLine("PASS | {0} | closed at {1} | visitor at {2}", Path.GetFileName(path), closed, visitor);
        }

        static void Draw(string folder, Card card, Progress p, double seconds, string name, float scale)
        {
            Expect(!p.Ended, "Attempt to paint while playing");
            Size size = Card.Full;
            using (var image = new Bitmap((int)Math.Ceiling(size.Width * scale), (int)Math.Ceiling(size.Height * scale)))
            {
                using (Graphics g = Graphics.FromImage(image)) card.Paint(g, p, seconds, scale);
                image.Save(Path.Combine(folder, name + ".png"), ImageFormat.Png);
            }
        }

        static void Review(string directory, string folder, string route)
        {
            var start = new Launch(directory, route);
            Expect(!start.Packed && start.Game.Arguments.EndsWith("-PalaceLoad=" + start.Token) &&
                !start.Game.Arguments.Contains("-PalaceBoot="), "Wrong editor launch mode");
            Expect(start.Log.EndsWith(@"editor-" + route + @"\Saved\Logs\Regia.log"), "Wrong profile");
            if (Launch.Destination(route) != null)
            {
                string flags = start.Game.Arguments;
                Expect(flags.Contains(" -PalaceVisit=" + Launch.Destination(route) + " ") &&
                    !flags.Contains(" -HagiaSophia ") && flags.Contains(" -NoYardSave ") &&
                    flags.Contains("editor-" + route + "\""), "Wrong walk, destination or save profile");
                bool portrait = File.Exists(Path.Combine(start.Game.WorkingDirectory, "Saved", "TrialPortrait.ini"));
                Expect(flags.Contains(" -TrialPortrait ") == portrait, "Check local portrait option");
            }
            foreach (bool pt in new [] {false, true})
            using (var card = new Card(route, pt, start.Palace))
            {
                string id = route + (pt ? "-pt" : "-en");
                var p = new Progress(Key);
                p.Read(Command);
                p.Read(Map);
                p.Read("LogLoad: Game class is 'DistrictMode'");
                Draw(folder, card, p, 43, id, pt ? 1.25f : 1f);
                if (route != "Descent") continue;
                p.Read("LogWorld: Bringing World /Game/OldCity/FirstHill.FirstHill up for play");
                p.Read("LogLoad: Took 45.86 seconds to LoadMap(/Game/OldCity/FirstHill)");
                for (int i = 0; i < 21; i++) p.Read(Texture);
                Draw(folder, card, p, 71, id + "-view", 1);
                p.Read(Initialized);
                p.Read(Visit);
                p.Read(Texture);
                Expect(p.Ended, "Should stay closed");
            }
            Console.WriteLine("PASS | " + route + " | shortcut settings and English/Portuguese paint");
        }

        static void PulseChecks(string folder)
        {
            string token = Guid.NewGuid().ToString("N");
            var state = new Progress(token);
            string path = Path.Combine(folder, "Pulse-" + token + ".txt");
            var tail = new LogTail(path);
            try
            {
                foreach (string record in new [] {Guid.NewGuid().ToString("N") + " 6", token + " ", token + " 7", token + " 66"})
                {
                    File.WriteAllText(path, record, Encoding.ASCII);
                    tail.PollPulse(state, 1);
                    Expect(!state.Attached && !state.Ended, "Foreign or malformed ticket");
                }
                foreach (int step in new [] {1, 2, 3, 4, 5, 2, 6, 1})
                {
                    File.WriteAllText(path, token + " " + step, Encoding.ASCII);
                    tail.PollPulse(state, 2);
                    Expect(state.Attached, "Missing build record");
                    if (!state.Ended) Expect((int)state.Stage >= step && step < 6, "Boot milestone");
                    if (state.Stage == Step.FirstView && step == 2) Expect(!state.Ended, "Premature close");
                }
                Expect(state.Ended && state.Stage == Step.FirstView, "A later map reopened the card");
                var shortStart = new Progress(token);
                shortStart.ReadPulse(token + " 6", .2);
                Expect(shortStart.Finished(.2), "The first poll missed an unusually fast boot");

                var stalled = new Progress(token);
                stalled.ReadPulse(token + " 4", 1);
                stalled.ReadPulse(Guid.NewGuid().ToString("N") + " 5", 2);
                Expect(!stalled.Finished(599.9) && stalled.Finished(600), "Premature package timeout");

                // A stale step 5 can be reread until exit, overwritten by an
                // incomplete ticket, or lost altogether. None may reset the clock.
                var missed = new Progress(token);
                File.WriteAllText(path, token + " 5", Encoding.ASCII);
                tail.PollPulse(missed, 103);
                tail.PollPulse(missed, 106);
                File.WriteAllText(path, token + " 3", Encoding.ASCII);
                tail.PollPulse(missed, 107);
                File.WriteAllText(path, token + " ", Encoding.ASCII);
                tail.PollPulse(missed, 107.5);
                File.Delete(path);
                tail.PollPulse(missed, 107.9);
                Expect(missed.Stage == Step.FirstView && !missed.Finished(107.9) && missed.Finished(108),
                    "Missing final ticket must dismiss five seconds after the first package map load");
                var nearEnd = new Progress(token);
                nearEnd.ReadPulse(token + " 5", 598);
                Expect(!nearEnd.Finished(599) && nearEnd.Finished(600), "Final grace extended watchdog");
            }
            finally { if (File.Exists(path)) File.Delete(path); }
            Console.WriteLine("PASS | packaged startup ticket, partial writes, fast launch, missing final ticket, single close");
        }

        public static int Main(string[] args)
        {
            string root = AppDomain.CurrentDomain.BaseDirectory;
            string qa = Path.Combine(root, "Check");
            Directory.CreateDirectory(qa);
            OrderChecks();
            LogChecks(qa);
            PulseChecks(qa);
            if (args.Length > 0 && args[0] != "-") Replay(qa, args[0], true);
            if (args.Length > 1 && args[1] != "-") Replay(qa, args[1], false);
            string[] routes = {"Descent", "Sanctuary", "Tribunal", "Gardens", "Court", "OldWing", "Boukoleon"};
            string[] sites = {null, null, null, "Gardens", "Tribunal", "Daphne", "Boukoleon"};
            for (int i = 0; i < routes.Length; ++i)
            {
                string route = routes[i], site = sites[i];
                Expect(Launch.Destination(route) == site, "Wrong arrival for " + route);
                Review(root, qa, route);
                if (args.Length > 2 && site != null)
                {
                    var game = new Launch(root, route, args[2]);
                    Expect(game.Packed && game.Log.EndsWith(@"game-" + route + @"\Saved\PalaceStart.txt"), "Wrong shipping profile");
                    string package = Path.GetFullPath(args[2]);
                    Expect(game.Game.WorkingDirectory == package && game.Game.FileName ==
                        Path.Combine(package, @"Regia\Binaries\Win64\Regia-Win64-Shipping.exe"), "Wrong package root");
                    string flags = game.Game.Arguments;
                    string profile = Path.Combine(game.Palace, "TestProfiles", "game-" + route);
                    Expect(flags.Contains("-NoYardSave ") && flags.Contains("-PalaceVisit=" + site + " ")
                        && flags.Contains(" -UserDir=\"" + profile + "\" ") && !flags.Contains("-PalaceLoad=")
                        && !flags.Contains("-TrialPortrait") && flags.EndsWith("-PalaceBoot=" + game.Token),
                        "Check the isolated package walk");
                    Console.WriteLine("PASS | " + route + " | packaged arrival " + site + " and isolated profile");
                }
            }
            return 0;
        }
    }
}
