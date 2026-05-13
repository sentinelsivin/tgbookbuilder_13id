using System.Windows.Forms;

namespace TGBookBuilderDesktop;

public sealed partial class MainForm : Form
{
    private readonly TextBox _folderBox = new();
    private readonly TextBox _apiIdBox = new();
    private readonly TextBox _apiHashBox = new();
    private readonly TextBox _phoneBox = new();
    private readonly TextBox _titleBox = new();
    private readonly TextBox _postsBox = new();
    private readonly TextBox _logBox = new();
    private readonly NumericUpDown _limitBox = new();
    private readonly Button _collectButton = new();
    private readonly Button _testButton = new();
    private readonly Button _fullButton = new();

    private string RootDir => _folderBox.Text.Trim().Trim('"');
    private string ScriptsDir => Path.Combine(RootDir, "codebase");
    private string DataDir => Path.Combine(RootDir, "data");

    private string PythonPath
    {
        get
        {
            var venvPython = Path.Combine(ScriptsDir, ".venv", "Scripts", "python.exe");
            return File.Exists(venvPython) ? venvPython : "python";
        }
    }

    public MainForm()
    {
        Text = "TG Book Builder";
        Width = 980;
        Height = 780;
        MinimumSize = new System.Drawing.Size(860, 650);
        StartPosition = FormStartPosition.CenterScreen;

        var root = new TableLayoutPanel
        {
            Dock = DockStyle.Fill,
            ColumnCount = 1,
            RowCount = 6,
            Padding = new Padding(12),
        };
        root.RowStyles.Add(new RowStyle(SizeType.Absolute, 44));
        root.RowStyles.Add(new RowStyle(SizeType.Absolute, 118));
        root.RowStyles.Add(new RowStyle(SizeType.Absolute, 170));
        root.RowStyles.Add(new RowStyle(SizeType.Absolute, 86));
        root.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        root.RowStyles.Add(new RowStyle(SizeType.Absolute, 44));
        Controls.Add(root);

        root.Controls.Add(BuildFolderPanel(), 0, 0);
        root.Controls.Add(BuildTelegramPanel(), 0, 1);
        root.Controls.Add(BuildPostsPanel(), 0, 2);
        root.Controls.Add(BuildBookPanel(), 0, 3);
        root.Controls.Add(BuildLogPanel(), 0, 4);
        root.Controls.Add(BuildBottomPanel(), 0, 5);

        LoadSettings();
    }
}
