using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace Regia.PalaceLoading
{
    sealed class Launch
    {
        public readonly string Palace, Route, Log;
        public readonly bool Pt;
        public readonly string Token = Guid.NewGuid().ToString("N");
        public readonly ProcessStartInfo Game;

        public Launch(string directory, string route)
        {
            if (route != "Descent" && route != "Sanctuary" && route != "Tribunal")
                throw new ArgumentException("Open a palace shortcut in Play.");
            Route = route;
            Palace = Path.GetFullPath(Path.Combine(directory, ".."));
            var fields = File.ReadAllLines(Path.Combine(directory, route + ".txt"));
            if (fields.Length != 3 || !String.Equals(Path.GetFileName(fields[0]), "UnrealEditor.exe",
                    StringComparison.OrdinalIgnoreCase) || !File.Exists(fields[0]) || !Directory.Exists(fields[1]))
                throw new InvalidDataException("Check the original editor shortcut.");
            string args = fields[2];
            string profile = Path.Combine(Palace, "TestProfiles", "editor-" + route);
            if (!args.Contains("/Game/OldCity/FirstHill -game ") ||
                args.IndexOf("-UserDir=\"" + profile + "\"", StringComparison.OrdinalIgnoreCase) < 0)
                throw new InvalidDataException("Check the First Hill test profile.");
            Pt = args.IndexOf(" -PT ", StringComparison.OrdinalIgnoreCase) >= 0;
            Log = Path.Combine(profile, "Saved", "Logs", "Regia.log");
            Game = new ProcessStartInfo(fields[0], args + " -PalaceLoad=" + Token)
            {
                UseShellExecute = false, WorkingDirectory = fields[1]
            };
        }
    }

    sealed class LoadingWindow : Form
    {
        [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
        [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr window, out uint process);
        [DllImport("user32.dll")] static extern bool SetProcessDPIAware();

        readonly Launch launch;
        readonly Card card;
        readonly LogTail log;
        readonly Progress state;
        readonly Stopwatch clock = new Stopwatch();
        readonly Timer timer = new Timer { Interval = 160 };
        Process game;
        float scale;
        bool compact;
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
            Place(Screen.FromPoint(Cursor.Position).WorkingArea, false);
            timer.Tick += UpdateProgress;
        }

        void Place(Rectangle bounds, bool strip)
        {
            area = bounds;
            compact = strip;
            var size = compact ? Card.Strip : Card.Full;
            scale = Math.Min(scale, Math.Min((area.Width - 16f) / size.Width, (area.Height - 16f) / size.Height));
            int w = (int)Math.Ceiling(size.Width * scale);
            int h = (int)Math.Ceiling(size.Height * scale);
            Bounds = new Rectangle(area.Left + (area.Width - w) / 2,
                compact ? area.Bottom - h - 8 : area.Top + (area.Height - h) / 2, w, h);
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
            log.Poll(state, elapsed);
            if (state.Finished(elapsed)) { Close(); return; }

            // Stay over our own game only. Alt-Tab must leave other applications alone.
            IntPtr front = GetForegroundWindow();
            uint pid;
            GetWindowThreadProcessId(front, out pid);
            bool inGame = pid == game.Id;
            if (TopMost != inGame) TopMost = inGame;
            if (WindowState == FormWindowState.Minimized) return;
            var bounds = inGame ? Screen.FromHandle(front).WorkingArea : area;
            bool playing = state.Stage == Step.Playing;
            if (playing != compact || bounds != area) Place(bounds, playing);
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
            if (e.Button == MouseButtons.Left && (compact || Card.CloseBox.Contains((int)(e.X / scale), (int)(e.Y / scale))))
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
                var start = new Launch(AppDomain.CurrentDomain.BaseDirectory, args.Length == 1 ? args[0] : "");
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
