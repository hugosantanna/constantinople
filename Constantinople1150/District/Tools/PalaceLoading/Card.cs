using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;

namespace Regia.PalaceLoading
{
    // Small GDI+ card drawn before the game has a viewport. The same painter
    // draws the review images without creating windows or running the game.
    sealed class Card : IDisposable
    {
        public static readonly Size Full = new Size(664, 330);
        public static readonly Size Strip = new Size(430, 68);
        public static readonly Rectangle CloseBox = new Rectangle(614, 10, 40, 40);
        static readonly Color Ink = Color.FromArgb(9, 21, 23), Slate = Color.FromArgb(31, 57, 59),
            Brass = Color.FromArgb(169, 128, 73), Gold = Color.FromArgb(242, 205, 142),
            Ivory = Color.FromArgb(255,244,221), Mist = Color.FromArgb(185,202,202);
        readonly string[] stages;
        readonly string title;
        readonly bool pt;
        readonly Bitmap backdrop;
        readonly Font large = new Font("Georgia", 38, FontStyle.Regular, GraphicsUnit.Pixel);
        readonly Font text = new Font("Segoe UI", 18, FontStyle.Regular, GraphicsUnit.Pixel);
        readonly Font small = new Font("Segoe UI", 14, FontStyle.Regular, GraphicsUnit.Pixel);
        readonly Font label = new Font("Segoe UI", 13, FontStyle.Bold, GraphicsUnit.Pixel);
        readonly Font clock = new Font("Consolas", 17, FontStyle.Regular, GraphicsUnit.Pixel);

        public Card(string route, bool portuguese, string palace)
        {
            pt = portuguese;
            stages = pt
                ? new [] {"Iniciando o jogo", "Preparando o motor gráfico", "Carregando a Primeira Colina",
                    "Preparando os edifícios", "Povoando as ruas", "Preparando a primeira vista"}
                : new [] {"Starting the game", "Preparing the engine", "Loading First Hill",
                    "Preparing the buildings", "Populating the streets", "Preparing the first view"};
            string photo;
            switch (route)
            {
                case "Descent":
                    title = pt ? "A descida de Dafne" : "The Daphne descent";
                    photo = @"Pictures\Daphne-Entrance.jpg"; break;
                case "Tribunal":
                    title = pt ? "O Grande Palácio" : "The Great Palace";
                    photo = @"Parts\Augusteus\QA\Axial.jpg"; break;
                case "Sanctuary":
                    title = pt ? "O santuário" : "The sanctuary";
                    photo = @"Pictures\Sanctuary-Study.jpg"; break;
                default: throw new ArgumentException("Unknown palace destination");
            }

            backdrop = new Bitmap(Full.Width, Full.Height);
            using (var g = Graphics.FromImage(backdrop))
            {
                g.Clear(Ink);
                var panel = new Rectangle(0, 0, Full.Width, 228);
                using (var sky = new LinearGradientBrush(panel, Slate, Ink, 90f))
                    g.FillRectangle(sky, panel);
                try
                {
                    using (var scene = Image.FromFile(Path.Combine(palace, photo)))
                    {
                        float scale = Math.Max(panel.Width / (float)scene.Width, panel.Height / (float)scene.Height);
                        float w = scene.Width * scale, h = scene.Height * scale;
                        g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                        g.SetClip(panel);
                        g.DrawImage(scene, (panel.Width - w) / 2, (panel.Height - h) / 2, w, h);
                        g.ResetClip();
                    }
                }
                catch (IOException) { }
                catch (ArgumentException) { }
                catch (OutOfMemoryException) { } // GDI+ reports malformed image data this way.
                catch (UnauthorizedAccessException) { }
                using (var shade = new LinearGradientBrush(panel, Color.FromArgb(176, Ink), Color.FromArgb(0, Ink), 0f))
                    g.FillRectangle(shade, panel);
                var fade = new Rectangle(0, 64, panel.Width, panel.Height - 64);
                using (var wash = new LinearGradientBrush(fade, Color.FromArgb(0, Ink), Ink, 90f))
                    g.FillRectangle(wash, fade);
                g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
                g.SmoothingMode = SmoothingMode.AntiAlias;
                using (var tint = new SolidBrush(Color.FromArgb(185, Ink))) g.FillEllipse(tint, 620, 16, 28, 28);
                using (var pen = new Pen(Ivory, 1.5f))
                {
                    g.DrawLine(pen, 629, 25, 639, 35);
                    g.DrawLine(pen, 629, 35, 639, 25);
                }
                Mark(g, 43, 152);
                Write(g, pt ? "C O N S T A N T I N O P L A    /    1 1 5 0" : "C O N S T A N T I N O P L E    /    1 1 5 0",
                    label, Gold, 65, 142);
                Write(g, title, large, Ivory, 27, 165);
            }
        }

        static void Mark(Graphics g, int x, int y)
        {
            var saved = g.Save();
            g.TranslateTransform(x, y);
            using (var p = new Pen(Gold, 1.3f))
            {
                g.DrawRectangle(p, -8, -8, 16, 16);
                g.RotateTransform(45);
                g.DrawRectangle(p, -8, -8, 16, 16);
                g.DrawRectangle(p, -3, -3, 6, 6);
            }
            g.Restore(saved);
        }

        static void Write(Graphics g, string value, Font font, Color color, int x, int y, bool right = false)
        {
            using (var brush = new SolidBrush(color))
            using (var fmt = new StringFormat())
            {
                if (right) fmt.Alignment = StringAlignment.Far;
                g.DrawString(value, font, brush, new PointF(x, y), fmt);
            }
        }

        // Completed steps stay solid. Only the current step has a travelling light.
        static void Rail(Graphics g, int x, int y, int length, int height, int pieces, int done, double time)
        {
            int width = (length + 4) / pieces - 4;
            using (var track = new SolidBrush(Slate))
            using (var fill = new SolidBrush(Gold))
            using (var active = new SolidBrush(Brass))
            {
                for (int i = 0; i < pieces; i++, x += width + 4)
                {
                    g.FillRectangle(i < done ? fill : track, x, y, width, height);
                    if (i != done) continue;
                    int shine = width / 3;
                    int offset = (int)((0.5 - 0.5 * Math.Cos(3 * time)) * (width - shine));
                    g.FillRectangle(active, x, y, width, height);
                    g.FillRectangle(fill, x + offset, y, shine, height);
                }
            }
        }

        public void Paint(Graphics g, Progress p, double seconds, float scale)
        {
            var original = g.Save();
            g.ScaleTransform(scale, scale);
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            bool compact = p.Stage == Step.Playing;
            Size size = compact ? Strip : Full;
            string textures = pt ? "Texturas iniciadas" : "Texture jobs started";
            if (compact)
            {
                g.Clear(Ink);
                bool prompt = seconds - p.Entered < 5;
                bool active = p.ShowActivity(seconds);
                if (prompt)
                {
                    using (var p1 = new Pen(Brass)) g.DrawRectangle(p1, 18, 16, 42, 31);
                    Write(g, "F9", label, Gold, 29, 22);
                    Write(g, title, text, Ivory, 73, 19);
                }
                else
                {
                    Mark(g, 30, 31);
                    Write(g, textures + "   " + p.TextureJobs, text, Ivory, 56, 18);
                }
                Write(g, prompt ? (pt ? "Pronto" : "Ready") : TimeSpan.FromSeconds(seconds).ToString(@"mm\:ss"),
                    small, Mist, 381, 23, true);
                Write(g, "×", text, Ivory, 397, 18);
                Rail(g, 0, 64, size.Width, 4, 1, active ? 0 : 1, seconds);
            }
            else
            {
                g.DrawImage(backdrop, 0, 0, size.Width, size.Height);
                int stage = (int)p.Stage;
                Write(g, stages[stage], text, Ivory, 30, 222);
                Write(g, TimeSpan.FromSeconds(seconds).ToString(@"mm\:ss"), clock, Gold, 634, 224, true);
                Rail(g, 32, 260, 602, 6, stages.Length, stage, seconds);
                Write(g, String.Format(pt ? "Etapa {0} de {1}" : "Stage {0} of {1}", stage + 1, stages.Length),
                    small, Mist, 30, 280);
                string detail = pt ? "Use F9 quando puder se mover" : "Press F9 once you can move";
                if (p.ShowActivity(seconds)) detail = textures + "   " + p.TextureJobs;
                if (!p.Attached && seconds > 20) detail = pt ? "Aguardando o registro do jogo" : "Waiting for the game log";
                Write(g, detail, small, Mist, 634, 280, true);
            }
            using (var frame = new Pen(Brass, 1)) g.DrawRectangle(frame, 0, 0, size.Width - 1, size.Height - 1);
            g.Restore(original);
        }

        public void Dispose()
        {
            backdrop.Dispose(); large.Dispose(); text.Dispose(); small.Dispose(); label.Dispose(); clock.Dispose();
        }
    }
}
