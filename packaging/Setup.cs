// Offline, per-user, side-by-side setup for the Windows preview.
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyTitle("AEGIS Learning Studio Preview")]
[assembly: AssemblyVersion("3.0.0.1")]

internal static class Setup {
    const string Title = "AEGIS AI  /  Learning Studio";
    const string Release = "3.0.0-preview.1";

    // The only accepted archive is the one embedded at build time.
    static void Extract(string target) {
        target = Path.GetFullPath(target);
        if (Directory.Exists(target) || File.Exists(target))
            throw new IOException("The destination already exists. Your files were left in place.");
        string parent = Path.GetDirectoryName(target);
        Directory.CreateDirectory(parent);
        string stage = Path.Combine(parent, "AEGIS-stage-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(stage);
        string prefix = stage + Path.DirectorySeparatorChar;
        using (Stream bytes = Assembly.GetExecutingAssembly().GetManifestResourceStream("app.zip"))
        using (var zip = new ZipArchive(bytes, ZipArchiveMode.Read)) {
            foreach (ZipArchiveEntry entry in zip.Entries) {
                string name = entry.FullName;
                if (name.Contains(":") || Path.IsPathRooted(name) || name.Contains(".."))
                    throw new IOException("Invalid package entry.");
                string dest = Path.GetFullPath(Path.Combine(stage, name));
                if (!dest.StartsWith(prefix, StringComparison.OrdinalIgnoreCase))
                    throw new IOException("Invalid package path.");
                Directory.CreateDirectory(Path.GetDirectoryName(dest));
                using (Stream source = entry.Open())
                using (var output = new FileStream(dest, FileMode.CreateNew, FileAccess.Write))
                    source.CopyTo(output);
            }
        }
        Directory.Move(stage, target);
    }

    [STAThread]
    static int Main(string[] args) {
        if (args.Length > 0) {
            // CI smoke test. No shortcut or browser launch, no overwrite.
            if (args.Length != 2 || args[0] != "--extract-only") return 2;
            try { Extract(args[1]); return 0; } catch { return 1; }
        }
        Application.EnableVisualStyles();
        string target = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                                     "Programs", "AEGIS Learning Studio", Release);
        string start = Path.Combine(target, "Start AEGIS.bat");
        var window = new Form {
            Text = Title, ClientSize = new Size(510, 330), FormBorderStyle = FormBorderStyle.FixedDialog,
            MaximizeBox = false, MinimizeBox = false, StartPosition = FormStartPosition.CenterScreen,
            BackColor = Color.FromArgb(17,25,43), ForeColor = Color.White, Font = new Font("Segoe UI", 10),
            AutoScaleMode = AutoScaleMode.Dpi
        };
        var heading = new Label { Left=26, Top=22, Width=464, Height=50, Text="AEGIS Learning Studio",
                                  Font=new Font("Segoe UI", 20, FontStyle.Bold) };
        var text = new Label { Left=29, Top=80, Width=456, Height=114, ForeColor=Color.FromArgb(200,211,236),
            Text="Academy preview  /  " + Release + "\r\nIncludes Python. Uses a separate preview workspace. No administrator access or downloads required.\r\n\r\n" + target };
        var shortcut = new CheckBox { Left=29, Top=197, Width=454, Height=30, Text="Add a Start menu shortcut for this Windows account" };
        var install = new Button { Left=27, Top=251, Width=264, Height=46, Text="Install preview", FlatStyle=FlatStyle.Flat,
                                   BackColor=Color.FromArgb(170,184,255), ForeColor=Color.FromArgb(20,27,48) };
        var cancel = new Button { Left=307, Top=251, Width=172, Height=46, Text="Cancel", FlatStyle=FlatStyle.Flat };
        cancel.Click += delegate { window.Close(); };
        bool ready = false;
        install.Click += delegate {
            install.Enabled = false;
            try {
                if (ready) {
                    Process.Start(new ProcessStartInfo(Path.Combine(target, "runtime", "python.exe"),
                        "-I -B -m aegis --db \"" + Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                        "AEGIS AI Preview", "preview.sqlite3") + "\"") { UseShellExecute = false, WorkingDirectory = target });
                    window.Close();
                    return;
                }
                Extract(target);
                ready = true;
                heading.Text = "Ready to learn";
                text.Text = "Start AEGIS now or open Start AEGIS.bat in the folder below. Use Quit AEGIS in the sidebar to stop your local session.\r\n\r\n" + target;
                install.Text = "Open AEGIS";
                cancel.Text = "Close";
                shortcut.Visible = false;
                if (shortcut.Checked) {
                    string menu = Environment.GetFolderPath(Environment.SpecialFolder.Programs);
                    string link = Path.Combine(menu, "AEGIS Academy " + Release + ".lnk");
                    if (File.Exists(link)) throw new IOException("Start menu shortcut already exists.");
                    dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
                    dynamic item = shell.CreateShortcut(link);
                    item.TargetPath = start;
                    item.WorkingDirectory = target;
                    item.Save();
                }
            } catch (Exception ex) {
                MessageBox.Show(window, ex.Message, Title, MessageBoxButtons.OK, MessageBoxIcon.Warning);
            } finally { install.Enabled = true; }
        };
        window.Controls.AddRange(new Control[] {heading, text, shortcut, install, cancel});
        window.AcceptButton = install;
        window.CancelButton = cancel;
        Application.Run(window);
        return 0;
    }
}
