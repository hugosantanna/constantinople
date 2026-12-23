// Compile with TwoShores.ps1. The embedded views come from the actual package.
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using System.Web.Script.Serialization;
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
    static readonly Assembly Package = Assembly.GetExecutingAssembly();
    static readonly bool ResidentStart = Package.GetManifestResourceInfo("Mangana") != null;
    static readonly string[] IDs = ResidentStart
        ? new[]{"Resident", "Milion", "Longsword", "Training", "Wardrobe", "Models", "Language"}
        : new[]{"Galata", "Milion", "Resident", "Training", "Wardrobe", "Models", "Longsword", "Language"};
    static readonly int Language = IDs.Length - 1;
    static readonly Rectangle[] Areas = ResidentStart ? new[] {
        new Rectangle(32,114,471,388), new Rectangle(521,114,471,388),
        new Rectangle(32,520,320,55), new Rectangle(352,520,196,55),
        new Rectangle(548,520,234,55), new Rectangle(782,520,210,55),
        new Rectangle(896,28,96,40)} : new[] {
        new Rectangle(32,114,471,388), new Rectangle(521,114,471,388),
        new Rectangle(32,520,264,55), new Rectangle(296,520,146,55),
        new Rectangle(442,520,176,55), new Rectangle(618,520,154,55),
        new Rectangle(772,520,220,55),
        new Rectangle(896,28,96,40)};
    static readonly BuildStamp Build = ReadBuild();
    readonly Image[] views = { Picture(ResidentStart ? "Mangana" : "Galata"), Picture("Milion") };
    readonly Timer pulse = new Timer { Interval = 220 };
    readonly Stopwatch clock = new Stopwatch();
    bool pt = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == "pt";
    int selected, stage;
    string ticket, receipt;
    Process player;

    public sealed class BuildStamp
    {
        public string git_commit { get; set; }
        public string shipping_sha256 { get; set; }
        public string first_hill { get; set; }
        public string galata { get; set; }
        public string galata_scene { get; set; }
    }
    static BuildStamp ReadBuild()
    {
        using (var data = Package.GetManifestResourceStream("Build"))
        {
            if (data == null) return null;
            using (var reader = new StreamReader(data))
                return new JavaScriptSerializer().Deserialize<BuildStamp>(reader.ReadToEnd());
        }
    }
    static Image Picture(string id)
    {
        using (var src = Assembly.GetExecutingAssembly().GetManifestResourceStream(id))
        using (var img = Image.FromStream(src)) return new Bitmap(img);
    }
    TwoShores()
    {
        Text = ResidentStart ? "Constantinople 1150 | First Hill | Development" : "Constantinople 1150 | Two Shores | Development";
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
        switch (IDs[i])
        {
            case "Galata": return "Galata";
            case "Milion": return ResidentStart ? "Milion" : T("First Hill","Primeira Colina");
            case "Resident": return ResidentStart ? "Mangana" : T("Mangana  ·  Start or continue","Mangana  ·  Jogar ou continuar");
            case "Training": return T("Bronze Yard","Pátio de Bronze");
            case "Models": return T("Model gallery","Galeria de modelos");
            case "Longsword": return T("Longsword practice","Treino com espada longa");
            case "Wardrobe": return T("Training · Wardrobe","Treino · Trajes");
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
        Label(g,T("DEVELOPMENT","DESENVOLVIMENTO"),34,39,12,Gold,false,false);
        Label(g,Build == null ? T("Preview","Prévia") : Build.git_commit.Substring(0,8),34,60,13,Muted,false,false);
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
            Cover(g,views[selected<2 ? selected : (ResidentStart ? 0:1)],area);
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
            var heading = ResidentStart
                ? (i==0 ? T("PLAY AS A RESIDENT","JOGAR COMO MORADOR") : T("FREE WALK","PASSEIO LIVRE"))
                : (i==0 ? T("NORTH SHORE","MARGEM NORTE") : T("SOUTH SHORE","MARGEM SUL"));
            Label(g,heading,x,388,12,Gold,false,false);
            Label(g,Caption(i),x,425,37,TextInk,true,false);
            Label(g,i==0 ? (ResidentStart ? T("Start or continue your journey","Iniciar ou continuar sua jornada") :
                             T("Woodland path to the quay","Caminho do bosque até o cais")) :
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
            Label(g,Caption(i),rect.Left+rect.Width/2,rect.Top+rect.Height/2,i==Language?14:(ResidentStart?17:15),selected==i?Gold:TextInk);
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
        else if(key==Keys.Up) selected=selected<2 ? Language : (selected>=4 ? 1:0);
        else return base.ProcessCmdKey(ref msg,key);
        Invalidate();
        return true;
    }

    static string Flags(string id)
    {
        switch(id)
        {
            case "Galata": return "-GalataWalk";
            case "Milion": return "-FirstHill -Milion";
            case "Resident": return "-FirstHill -FirstHillGame -Expedition";
            case "Longsword": return "-FirstHill -BellVault -VaultMode=Solo -VaultWeapon=longsword -VaultCloseView";
            case "Training": return "-FirstHill -BronzeYard";
            case "Wardrobe": return "-FirstHill -BronzeYard -RegiaWardrobe";
            case "Models": return "-FirstHill -BronzeYard -RegiaModels" +
                (ResidentStart ? " -RegiaPose=warden/longsword/heavy@020:full-right34" : "");
            default: throw new ArgumentOutOfRangeException("id");
        }
    }
    static ProcessStartInfo Command(int mode, bool portuguese, string token, out string signal)
    {
        string profile=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                                    @"Constantinople1150\Development", ResidentStart ? "FirstHillTogether" : "TwoShores", IDs[mode]);
        signal=Path.Combine(profile,"Saved","PalaceStart.txt");
        return new ProcessStartInfo(Game, Flags(IDs[mode])+" -DistrictWalk -NoYardSave -PalaceBoot="+token+
            " -UserDir=\""+profile+"\" -windowed -ResX=1600 -ResY=900 "+(portuguese?"-PT":"-EN"))
            { WorkingDirectory=Root, UseShellExecute=false };
    }
    void Go()
    {
        if(selected==Language){pt=!pt; Invalidate(); return;}
        try
        {
            if(!File.Exists(Game) || !File.Exists(Path.Combine(Root,ResidentStart ? "RegiaBuild.json" : "TwoShores.json")))
                throw new FileNotFoundException(T("Keep this launcher beside the complete Windows folder.",
                                                 "Mantenha o aplicativo ao lado da pasta Windows completa."));
            if(!MatchingGame())
                throw new InvalidDataException(T("Use the launcher supplied with this build.",
                                                  "Use o iniciador que acompanha esta versão."));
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
    static bool MatchingGame()
    {
        if(Build==null) return false;
        var here = new JavaScriptSerializer().Deserialize<BuildStamp>(
            File.ReadAllText(Path.Combine(Root,ResidentStart ? "RegiaBuild.json" : "TwoShores.json")));
        if(here==null || here.git_commit!=Build.git_commit ||
           here.first_hill!=Build.first_hill || here.galata!=Build.galata || here.galata_scene!=Build.galata_scene ||
           !String.Equals(here.shipping_sha256,Build.shipping_sha256,StringComparison.OrdinalIgnoreCase)) return false;
        using(var sha=SHA256.Create())
        using(var file=File.OpenRead(Game))
        {
            var hash=BitConverter.ToString(sha.ComputeHash(file)).Replace("-","");
            return String.Equals(hash,Build.shipping_sha256,StringComparison.OrdinalIgnoreCase);
        }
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
                if(Build!=null && !MatchingGame()) return 4;
                // Exercise the same hit areas, keyboard route and command builder
                // used by the live menu. Proofs never create a player profile.
                menu.ticket=null;
                menu.selected=0;
                var input=new Message();
                for(int i=0;i<IDs.Length;i++)
                {
                    var area=Areas[i];
                    var point=new Point((area.Left+area.Width/2)*menu.ClientSize.Width/W,
                                        (area.Top+area.Height/2)*menu.ClientSize.Height/H);
                    if(menu.Hit(point)!=i || menu.selected!=i) return 5;
                    menu.ProcessCmdKey(ref input,Keys.Tab);
                    if(i==Language) continue;
                    foreach(bool portuguese in new[]{false,true})
                    {
                        string marker;
                        var x=Command(i,portuguese,"proof",out marker);
                        if(x.Arguments.Contains("-GalataWalk")!=(IDs[i]=="Galata") ||
                           x.Arguments.Contains("-FirstHill ")!=(IDs[i]!="Galata") ||
                           x.Arguments.Contains("-Milion")!=(IDs[i]=="Milion") ||
                           x.Arguments.Contains("-FirstHillGame")!=(IDs[i]=="Resident") ||
                           x.Arguments.Contains("-Expedition")!=(IDs[i]=="Resident") ||
                           x.Arguments.Contains("-BronzeYard")!=(IDs[i]=="Training" || IDs[i]=="Wardrobe" || IDs[i]=="Models") ||
                           x.Arguments.Contains("-RegiaWardrobe")!=(IDs[i]=="Wardrobe") ||
                           x.Arguments.Contains("-RegiaModels")!=(IDs[i]=="Models") ||
                           x.Arguments.Contains("-VaultWeapon=longsword")!=(IDs[i]=="Longsword") ||
                           !x.Arguments.EndsWith(portuguese?"-PT":"-EN",StringComparison.Ordinal) ||
                           !x.Arguments.Contains("-NoYardSave") || !marker.Contains(IDs[i])) return 2;
                    }
                }
                if(menu.selected!=0) return 5;
                File.WriteAllLines(Path.Combine(dir,"Modes.tsv"),
                    Array.ConvertAll(IDs,id=>id+(id=="Language"?"":"\t"+Flags(id))));
                return 0;
            }
            if(args.Length>0) return 3;
            Application.Run(menu);
            return 0;
        }
    }
}
