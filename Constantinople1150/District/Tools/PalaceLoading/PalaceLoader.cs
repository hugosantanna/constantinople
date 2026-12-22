using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;

namespace Regia.PalaceLoading
{
    sealed class Launch
    {
        public readonly string Palace, Route, Log;
        public readonly bool Pt, Packed;
        public readonly string Token = Guid.NewGuid().ToString("N");
        public readonly ProcessStartInfo Game;

        public static string Destination(string route)
        {
            switch (route)
            {
                case "Gardens": return "Gardens";
                case "Court": return "Tribunal";
                case "OldWing": return "Daphne";
                case "Boukoleon": return "Boukoleon";
                default: return null;
            }
        }

        public Launch(string directory, string route, string package = null)
        {
            string destination = Destination(route);
            if (destination == null && route != "Descent" && route != "Sanctuary" && route != "Tribunal")
                throw new ArgumentException("Open a palace shortcut in Play.");
            Route = route;
            Palace = Path.GetFullPath(Path.Combine(directory, ".."));
            if (package != null)
            {
                if (destination == null || !Path.IsPathRooted(package))
                    throw new InvalidDataException("Check the Palace Complex shortcut.");
                string root = Path.GetFullPath(package);
                string exe = Path.Combine(root, @"Regia\Binaries\Win64\Regia-Win64-Shipping.exe");
                if (!File.Exists(exe) || !File.Exists(Path.Combine(root, "RegiaBuild.json")))
                    throw new FileNotFoundException("The First Hill development build is unavailable.", exe);
                string test = Path.Combine(Palace, "TestProfiles", "game-" + route);
                string saved = Path.Combine(test, "Saved");
                Directory.CreateDirectory(saved);
                Packed = true;
                Pt = false;
                Log = Path.Combine(saved, "PalaceStart.txt");
                Game = new ProcessStartInfo(exe, "-FirstHill -NoSplash -NoYardSave -Shoulder -EN -RegiaCap" +
                    " -windowed -ResX=1600 -ResY=900 -PalaceVisit=" + destination +
                    " -UserDir=\"" + test + "\" -PalaceBoot=" + Token)
                {
                    UseShellExecute = false, WorkingDirectory = root
                };
                return;
            }
            string source = destination == null ? route : "Tribunal";
            var fields = File.ReadAllLines(Path.Combine(directory, source + ".txt"));
            if (fields.Length != 3 || !String.Equals(Path.GetFileName(fields[0]), "UnrealEditor.exe",
                    StringComparison.OrdinalIgnoreCase) || !File.Exists(fields[0]) || !Directory.Exists(fields[1]))
                throw new InvalidDataException("Check the original editor shortcut.");
            string args = fields[2];
            string profile = Path.Combine(Palace, "TestProfiles", "editor-" + source);
            if (!args.Contains("/Game/OldCity/FirstHill -game ") ||
                args.IndexOf("-UserDir=\"" + profile + "\"", StringComparison.OrdinalIgnoreCase) < 0)
                throw new InvalidDataException("Check the First Hill test profile.");
            if (destination != null)
            {
                if (!args.Contains(" -NoYardSave ") || !args.Contains(" -HagiaSophia ") ||
                    args.Contains("-PalaceVisit=") || !args.Contains(profile))
                    throw new InvalidDataException("Check the base walk and its profile.");
                string local = Path.Combine(Palace, "TestProfiles", "editor-" + route);
                args = args.Replace(profile, local).Replace(" -HagiaSophia ", " -PalaceVisit=" + destination + " ");
                profile = local;
                // This optional rig belongs only to a local development game.
                if (File.Exists(Path.Combine(fields[1], "Saved", "TrialPortrait.ini")))
                    args += " -TrialPortrait -Shoulder";
                args += " -ini:Engine:[SystemSettings]:Editor.AsyncAssetCompilationMaxMemoryUsage=4,[SystemSettings]:Editor.AsyncTextureCompilationMaxConcurrency=1";
            }
            Pt = args.IndexOf(" -PT ", StringComparison.OrdinalIgnoreCase) >= 0;
            Log = Path.Combine(profile, "Saved", "Logs", "Regia.log");
            Game = new ProcessStartInfo(fields[0], args + " -PalaceLoad=" + Token)
            {
                UseShellExecute = false, WorkingDirectory = fields[1]
            };
        }
    }

    // Changing Form.TopMost may also activate a window. Keep this decision
    // independent of WinForms so the offline tests can exercise Alt-Tab.
    static class CardOrder
    {
        const uint SWP_NOSIZE = 1, SWP_NOMOVE = 2, SWP_NOACTIVATE = 0x10;
        public const uint Flags = SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE;
        static readonly IntPtr HWND_TOPMOST = new IntPtr(-1);
        static readonly IntPtr HWND_NOTOPMOST = new IntPtr(-2);
        static readonly IntPtr HWND_BOTTOM = new IntPtr(1);

        public static bool CanCover(string windowClass, IntPtr owner)
        {
            // Native message boxes and owned Slate dialogs share the game PID.
            return owner == IntPtr.Zero && String.Equals(windowClass, "UnrealWindow", StringComparison.Ordinal);
        }

        public static IntPtr? Change(bool raised, bool inGame, bool cardActive)
        {
            if (raised == inGame) return null;
            if (inGame) return HWND_TOPMOST;
            // NOTOPMOST still covers ordinary windows. Use it only when the
            // user has specifically switched back to the card itself.
            return cardActive ? HWND_NOTOPMOST : HWND_BOTTOM;
        }
    }

    sealed class LoadingWindow : Form
    {
        [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
        [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr window, out uint process);
        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        static extern int GetClassName(IntPtr window, StringBuilder name, int capacity);
        [DllImport("user32.dll")] static extern IntPtr GetWindow(IntPtr window, uint command);
        [DllImport("user32.dll")] static extern bool IsWindowEnabled(IntPtr window);
        const uint GW_OWNER = 4;
        [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
        [DllImport("user32.dll")] static extern bool SetWindowPos(IntPtr window, IntPtr after,
            int x, int y, int width, int height, uint flags);

        readonly Launch launch;
        readonly Card card;
        readonly LogTail log;
        readonly Progress state;
        readonly Stopwatch clock = new Stopwatch();
        readonly Timer timer = new Timer { Interval = 160 };
        readonly StringBuilder windowClass = new StringBuilder(64);
        Process game;
        bool raised;
        float scale;
        Rectangle area;

        LoadingWindow(Launch destination)
        {
            launch = destination;
            card = new Card(launch.Route, launch.Pt, launch.Palace);
            state = new Progress(launch.Token);
            log = new LogTail(launch.Log);
            Text = launch.Pt ? "Constantinopla 1150 • Carregando" : "Constantinople 1150 • Loading";
            FormBorderStyle = FormBorderStyle.None;
            AutoScaleMode = AutoScaleMode.None;
            StartPosition = FormStartPosition.Manual;
            DoubleBuffered = true;
            BackColor = Color.FromArgb(9, 21, 23);
            using (var g = CreateGraphics()) scale = g.DpiX / 96f;
            Place(Screen.FromPoint(Cursor.Position).WorkingArea);
            timer.Tick += UpdateProgress;
        }

        void Place(Rectangle bounds)
        {
            area = bounds;
            var size = Card.Full;
            scale = Math.Min(scale, Math.Min((area.Width - 16f) / size.Width, (area.Height - 16f) / size.Height));
            int w = (int)Math.Ceiling(size.Width * scale);
            int h = (int)Math.Ceiling(size.Height * scale);
            Bounds = new Rectangle(area.Left + (area.Width - w) / 2, area.Top + (area.Height - h) / 2, w, h);
        }

        protected override void OnShown(EventArgs e)
        {
            base.OnShown(e);
            Refresh();
            try
            {
                clock.Start();
                game = Process.Start(launch.Game);
                timer.Start();
            }
            catch (System.ComponentModel.Win32Exception ex)
            {
                MessageBox.Show(this, ex.Message, Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                Close();
            }
        }

        void UpdateProgress(object sender, EventArgs e)
        {
            if (game == null || game.HasExited) { Close(); return; }
            double elapsed = clock.Elapsed.TotalSeconds;
            if (launch.Packed) log.PollPulse(state, elapsed);
            else log.Poll(state);
            if (state.Finished(elapsed)) { Close(); return; }

            // Stay over our own game only. Alt-Tab must leave other applications alone.
            IntPtr front = GetForegroundWindow();
            uint pid;
            bool minimized = WindowState == FormWindowState.Minimized;
            bool inGame = !minimized && front != IntPtr.Zero &&
                GetWindowThreadProcessId(front, out pid) != 0 && pid == game.Id &&
                IsWindowEnabled(front) && GetClassName(front, windowClass, windowClass.Capacity) > 0 &&
                CardOrder.CanCover(windowClass.ToString(), GetWindow(front, GW_OWNER)) &&
                GetForegroundWindow() == front;
            var after = CardOrder.Change(raised, inGame, front == Handle);
            if (after.HasValue && SetWindowPos(Handle, after.Value, 0, 0, 0, 0, CardOrder.Flags))
                raised = inGame;
            if (minimized) return;
            var bounds = inGame ? Screen.FromHandle(front).WorkingArea : area;
            if (bounds != area) Place(bounds);
            Invalidate();
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            card.Paint(e.Graphics, state, clock.Elapsed.TotalSeconds, scale);
        }

        protected override void WndProc(ref Message m)
        {
            // A click on the card must never take keyboard focus from the visitor.
            if (m.Msg == 0x21 && game != null) { m.Result = (IntPtr)3; return; } // MA_NOACTIVATE
            base.WndProc(ref m);
        }

        protected override void OnMouseUp(MouseEventArgs e)
        {
            if (e.Button == MouseButtons.Left && Card.CloseBox.Contains((int)(e.X / scale), (int)(e.Y / scale)))
                Close();
            base.OnMouseUp(e);
        }

        protected override bool ProcessCmdKey(ref Message msg, Keys key)
        {
            if (key == Keys.Escape) { Close(); return true; }
            return base.ProcessCmdKey(ref msg, key);
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                timer.Dispose();
                card.Dispose();
                if (game != null) game.Dispose(); // Release our handle only. Never close the game.
            }
            base.Dispose(disposing);
        }

        [STAThread]
        static int Main(string[] args)
        {
            SetProcessDPIAware();
            Application.EnableVisualStyles();
            try
            {
                var start = new Launch(AppDomain.CurrentDomain.BaseDirectory,
                    args.Length == 1 || args.Length == 2 ? args[0] : "", args.Length == 2 ? args[1] : null);
                // An accidental second double-click during loading must not start another editor.
                bool first;
                using (var only = new System.Threading.Mutex(false, @"Local\RegiaPalaceLoading", out first))
                {
                    if (!first) return 0;
                    using (var window = new LoadingWindow(start)) Application.Run(window);
                }
                return 0;
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message + "\n\nLoading\\Originals", "Constantinople 1150", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return 1;
            }
        }
    }
}
