// Compile with TwoShores.ps1. The embedded photographs are fresh captures
// of these two cooked maps, with no dependency on the editor or a server.
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

internal sealed class TwoShores : Form
{
    const int W = 1024, H = 636;
    static readonly Color Ink = Color.FromArgb(12,24,31);
    static readonly Color Gold = Color.FromArgb(229,192,125);
    static readonly Color TextInk = Color.FromArgb(248,242,221);
    static readonly Color Muted = Color.FromArgb(185,201,200);
    static readonly string Root = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "Windows");
    static readonly string Game = Path.Combine(Root, @"Regia\Binaries\Win64\Regia-Win64-Shipping.exe");
    static readonly string[] IDs = {"Galata", "Milion", "Resident", "Training", "Wardrobe", "Models", "Language"};
    static readonly string[] Modes = {"-GalataWalk", "-FirstHill -Milion",
        "-FirstHill -FirstHillGame -Expedition", "-FirstHill -BronzeYard",
        "-FirstHill -BronzeYard -RegiaWardrobe", "-FirstHill -BronzeYard -RegiaModels"};
    static readonly Rectangle[] Areas = {
        new Rectangle(32,114,471,388), new Rectangle(521,114,471,388),
        new Rectangle(32,520,320,55), new Rectangle(352,520,196,55),
        new Rectangle(548,520,234,55), new Rectangle(782,520,210,55),
        new Rectangle(896,28,96,40)};
    readonly Image[] views = { Picture("Galata"), Picture("Milion") };
    readonly Timer pulse = new Timer { Interval = 220 };
    readonly Stopwatch clock = new Stopwatch();
    bool pt = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == "pt";
    int selected, stage;
    string ticket, receipt;
    Process player;

    static Image Picture(string id)
    {
        using (var src = Assembly.GetExecutingAssembly().GetManifestResourceStream(id))
        using (var img = Image.FromStream(src)) return new Bitmap(img);
    }
    TwoShores()
    {
        Text = "Constantinople 1150";
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        AutoScaleMode = AutoScaleMode.None;
        BackColor = Ink;
        DoubleBuffered = true;
        var space = Screen.PrimaryScreen.WorkingArea;
        var scale = Math.Min(1.0, Math.Min((space.Width-30.0)/W,(space.Height-68.0)/H));
        ClientSize = new Size((int)(W*scale),(int)(H*scale));
        pulse.Tick += CheckLoad;
    }

    string T(string en,string br) { return pt ? br : en; }
    string Caption(int i)
    {
        switch (i)
        {
            case 0: return "Galata";
            case 1: return T("First Hill","Primeira Colina");
            case 2: return T("Mangana  ·  Start or continue","Mangana  ·  Jogar ou continuar");
            case 3: return T("Bronze Yard","Pátio de Bronze");
            case 4: return T("Training · Wardrobe","Treino · Trajes");
            case 5: return T("Model gallery","Galeria de modelos");
            default: return T("PT-BR", "EN");
        }
    }

    static void Label(Graphics g, string s, int x, int y, float size, Color c,
                      bool display = false, bool center = true)
    {
        using (var font = new Font(display ? "Georgia" : "Segoe UI", size,
               display ? FontStyle.Regular : FontStyle.Bold, GraphicsUnit.Pixel))
        using (var b = new SolidBrush(c))
        using (var fmt = new StringFormat { Alignment = center ? StringAlignment.Center : StringAlignment.Near,
                                          LineAlignment = StringAlignment.Center })
            g.DrawString(s, font, b, x, y, fmt);
    }
    static void Divider(Graphics g, int y)
    {
        using (var pen = new Pen(Color.FromArgb(106,Gold),1))
            g.DrawLine(pen,32,y,W-32,y);
    }
    static void Cover(Graphics g,Image source, Rectangle dest)
    {
        double scale = Math.Max((double)dest.Width/source.Width,(double)dest.Height/source.Height);
        float w = (float)(dest.Width/scale), h = (float)(dest.Height/scale);
        g.DrawImage(source,dest,(source.Width-w)/2f,(source.Height-h)/2f,w,h,GraphicsUnit.Pixel);
    }

    protected override void OnPaint(PaintEventArgs e)
    {
        Draw(e.Graphics, ClientSize.Width, ClientSize.Height);
    }
    void Draw(Graphics g,int width,int height)
    {
        g.Clear(Ink);
        g.ScaleTransform((float)width/W,(float)height/H);
        g.SmoothingMode = SmoothingMode.AntiAlias;
        g.InterpolationMode = InterpolationMode.HighQualityBicubic;
        g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.AntiAliasGridFit;
        bool loading = ticket != null;
        Label(g,T("C O N S T A N T I N O P L E","C O N S T A N T I N O P L A"),512,44,28,TextInk,true);
        using (var p = new Pen(Color.FromArgb(150,Gold),1))
        {
            g.DrawLine(p,397,81,461,81); g.DrawLine(p,563,81,627,81);
            foreach (int x in new[]{461,563})
                g.DrawPolygon(p,new Point[]{new Point(x-4,81),new Point(x,77),new Point(x+4,81),new Point(x,85)});
        }
        Label(g,"1 1 5 0",512,80,17,Gold,true);
        if (loading)
        {
            var area = new Rectangle(32,114,960,388);
            Cover(g,views[selected==0 ? 0:1],area);
            using (var b = new LinearGradientBrush(area,Color.Transparent,Color.FromArgb(212,Ink),90f))
            {
                b.WrapMode=WrapMode.TileFlipXY;
                g.FillRectangle(b,area);
            }
            Label(g,Caption(selected),512,443,38,TextInk,true);
            string[] lines = pt ? new[]{"Abrindo o jogo","Preparando o mapa","Abrindo o mapa",
                "Carregando edifícios","Preparando as ruas","Preparando a vista"} :
                new[]{"Opening the game","Preparing the map","Opening the map",
                "Loading buildings","Preparing the streets","Preparing the view"};
            Label(g,lines[Math.Min(5,stage)],512,545,16,TextInk);
            using(var b = new SolidBrush(Color.FromArgb(52,Gold))) g.FillRectangle(b,280,578,464,3);
            using(var b = new SolidBrush(Gold)) g.FillRectangle(b,280,578,464*stage/6,3);
            return;
        }
        for (int i=0;i<2;++i)
        {
            var box = Areas[i];
            bool on = selected==i;
            Cover(g,views[i],box);
            if(!on) using(var b = new SolidBrush(Color.FromArgb(44,Ink))) g.FillRectangle(b,box);
            var fade = new Rectangle(box.X,box.Y+155,box.Width,233);
            using (var wash = new LinearGradientBrush(fade,Color.FromArgb(0,4,10,12),Color.FromArgb(249,4,10,12),90f))
            {
                wash.WrapMode=WrapMode.TileFlipXY;
                g.FillRectangle(wash,fade);
            }
            using (var pen = new Pen(on ? Gold : Color.FromArgb(80,Gold),on?2:1)) g.DrawRectangle(pen,box);
            int x = box.X+26;
            Label(g,i==0 ? T("NORTH SHORE","MARGEM NORTE") : T("SOUTH SHORE","MARGEM SUL"),x,388,12,Gold,false,false);
            Label(g,Caption(i),x,425,37,TextInk,true,false);
            Label(g,i==0 ? T("Woodland path to the quay","Caminho do bosque até o cais") :
                             T("From the Milion to Hagia Sophia","Do Milion até Santa Sofia"),x,467,15,TextInk,false,false);
            using(var pen = new Pen(on?Gold:Muted,2))
            {
                int end=box.Right-27;
                g.DrawLine(pen,end-28,428,end,428);
                g.DrawLines(pen,new[]{new Point(end-9,419),new Point(end,428),new Point(end-9,437)});
            }
        }
        for (int i=2;i<Areas.Length;i++)
        {
            var rect=Areas[i];
            if (selected==i) using(var b=new SolidBrush(Color.FromArgb(23,Gold))) g.FillRectangle(b,rect);
            Label(g,Caption(i),rect.Left+rect.Width/2,rect.Top+rect.Height/2,i==Modes.Length?14:17,selected==i?Gold:TextInk);
        }
        Divider(g,580);
        Label(g,T("WASD   Walk      ·      Shift   Run      ·      G   Fly      ·      V   Camera      ·      Esc   Controls",
                  "WASD   Andar      ·      Shift   Correr      ·      G   Voar      ·      V   Câmera      ·      Esc   Controles"),512,607,14,Muted);
    }

    int Hit(Point p)
    {
        for(int i=0;i<Areas.Length;i++)
            if(Areas[i].Contains(p.X*W/ClientSize.Width,p.Y*H/ClientSize.Height)) return i;
        return -1;
    }
    protected override void OnMouseMove(MouseEventArgs e)
    {
        if(ticket!=null) return;
        int h=Hit(e.Location);
        Cursor=h<0 ? Cursors.Default : Cursors.Hand;
        if(h>=0 && selected!=h) {selected=h; Invalidate();}
    }
    protected override void OnMouseClick(MouseEventArgs e)
    {
        int h=Hit(e.Location);
        if(ticket==null && e.Button==MouseButtons.Left && h>=0){ selected=h; Go(); }
    }
    protected override bool ProcessCmdKey(ref Message msg, Keys key)
    {
        if(key==Keys.Escape) Close();
        else if(ticket!=null) return base.ProcessCmdKey(ref msg,key);
        else if(key==Keys.Enter || key==Keys.Space) Go();
        else if(key==Keys.P) pt=!pt;
        else if(key==Keys.Tab || key==Keys.Right) selected=(selected+1)%Areas.Length;
        else if(key==(Keys.Shift|Keys.Tab) || key==Keys.Left) selected=(selected+Areas.Length-1)%Areas.Length;
        else if(key==Keys.Down) selected=selected<2 ? 2+2*selected : selected>=4 ? 1 : 0;
        else if(key==Keys.Up) selected=selected<2?Modes.Length:selected>=4?1:0;
        else return base.ProcessCmdKey(ref msg,key);
        Invalidate();
        return true;
    }

    static ProcessStartInfo Command(int mode, bool portuguese, string token, out string signal)
    {
        string profile=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                                    @"Constantinople1150\Development\TwoShores", IDs[mode]);
        signal=Path.Combine(profile,"Saved","PalaceStart.txt");
        return new ProcessStartInfo(Game, Modes[mode]+" -DistrictWalk -NoYardSave -PalaceBoot="+token+
            " -UserDir=\""+profile+"\" -windowed -ResX=1600 -ResY=900 "+(portuguese?"-PT":"-EN"))
            { WorkingDirectory=Root, UseShellExecute=false };
    }
    void Go()
    {
        if(selected==Modes.Length){pt=!pt; Invalidate(); return;}
        try
        {
            if(!File.Exists(Game) || !File.Exists(Path.Combine(Root,"TwoShores.json")))
                throw new FileNotFoundException(T("Keep this launcher beside the complete Windows folder.",
                                                 "Mantenha o aplicativo ao lado da pasta Windows completa."));
            ticket=Guid.NewGuid().ToString("N");
            var info=Command(selected,pt,ticket,out receipt);
            Directory.CreateDirectory(Path.GetDirectoryName(receipt));
            stage=0; Cursor=Cursors.Default;
            Invalidate(); Update();
            player=Process.Start(info);
            clock.Restart(); pulse.Start();
        }
        catch(Exception err){Fail(err.Message);}
    }
    void Fail(string reason)
    {
        pulse.Stop();ticket=null;Invalidate();
        MessageBox.Show(this,reason,Text,MessageBoxButtons.OK,MessageBoxIcon.Warning);
    }
    void CheckLoad(object sender,EventArgs args)
    {
        try
        {
            if(File.Exists(receipt))
            {
                var line=File.ReadAllText(receipt);
                if(line.Length==ticket.Length+2 && line.StartsWith(ticket+" ",StringComparison.Ordinal))
                {
                    int next=line[line.Length-1]-'0';
                    if(next>=1 && next<=6 && next>stage){stage=next;Invalidate();}
                }
            }
        }
        catch(IOException){} // Child is replacing the current milestone.
        catch(UnauthorizedAccessException){}
        if(stage==6 || clock.Elapsed.TotalMinutes>3){ Close();return; }
        if(player.HasExited)Fail(T("The game closed during startup.","O jogo fechou durante a inicialização."));
    }
    protected override void Dispose(bool disposing)
    {
        if(disposing)
        {
            pulse.Dispose();
            foreach(var i in views)i.Dispose();
            if(player!=null)player.Dispose();
        }
        base.Dispose(disposing);
    }

    [STAThread]
    static int Main(string[] args)
    {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        using(var menu=new TwoShores())
        {
            if(args.Length==2 && args[0]=="--proof")
            {
                var dir=Path.GetFullPath(args[1]);
                Directory.CreateDirectory(dir);
                for(int i=0;i<3;++i)
                {
                    menu.pt=i==1;menu.selected=i==0?0:1;
                    if(i==2){ menu.ticket="proof";menu.stage=3; }
                    using(var b=new Bitmap(W,H))
                    {
                        using(var g=Graphics.FromImage(b)) menu.Draw(g,W,H);
                        b.Save(Path.Combine(dir,"Menu"+i+".png"),ImageFormat.Png);
                    }
                }
                for(int i=0;i<Modes.Length;i++)
                {
                    string marker;
                    var x=Command(i,false,"proof",out marker);
                    if(x.Arguments.Contains("-GalataWalk")!=(i==0) ||
                       x.Arguments.Contains("-FirstHill ")!=(i!=0) ||
                       x.Arguments.Contains("-Milion")!=(i==1) ||
                       x.Arguments.Contains("-Expedition")!=(i==2) ||
                       x.Arguments.Contains("-BronzeYard")!=(i>=3) ||
                       x.Arguments.Contains("-RegiaWardrobe")!=(i==4) ||
                       x.Arguments.Contains("-RegiaModels")!=(i==5) ||
                       !x.Arguments.Contains("-NoYardSave") || !marker.Contains(IDs[i])) return 2;
                }
                return 0;
            }
            if(args.Length>0) return 3;
            Application.Run(menu);
            return 0;
        }
    }
}
