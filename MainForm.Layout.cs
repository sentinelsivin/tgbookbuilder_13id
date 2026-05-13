using System.Windows.Forms;

namespace TGBookBuilderDesktop;

public sealed partial class MainForm
{
    private Control BuildFolderPanel()
    {
        var panel = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 3 };
        panel.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 145));
        panel.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        panel.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 130));
        panel.Controls.Add(new Label { Text = "Корневая папка:", Dock = DockStyle.Fill, TextAlign = System.Drawing.ContentAlignment.MiddleLeft }, 0, 0);
        _folderBox.Dock = DockStyle.Fill;
        _folderBox.Text = @"S:\003_code\telegraph_book_builder_desktop";
        panel.Controls.Add(_folderBox, 1, 0);
        var browse = new Button { Text = "Выбрать", Dock = DockStyle.Fill };
        browse.Click += (_, _) => ChooseFolder();
        panel.Controls.Add(browse, 2, 0);
        return panel;
    }

    private Control BuildTelegramPanel()
    {
        var group = new GroupBox { Text = "Telegram", Dock = DockStyle.Fill };
        var grid = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 4, RowCount = 3, Padding = new Padding(8) };
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 90));
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 45));
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 90));
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 55));
        group.Controls.Add(grid);

        grid.Controls.Add(new Label { Text = "api_id", Dock = DockStyle.Fill, TextAlign = System.Drawing.ContentAlignment.MiddleLeft }, 0, 0);
        _apiIdBox.Dock = DockStyle.Fill;
        grid.Controls.Add(_apiIdBox, 1, 0);

        grid.Controls.Add(new Label { Text = "api_hash", Dock = DockStyle.Fill, TextAlign = System.Drawing.ContentAlignment.MiddleLeft }, 2, 0);
        _apiHashBox.Dock = DockStyle.Fill;
        _apiHashBox.UseSystemPasswordChar = true;
        grid.Controls.Add(_apiHashBox, 3, 0);

        grid.Controls.Add(new Label { Text = "Телефон", Dock = DockStyle.Fill, TextAlign = System.Drawing.ContentAlignment.MiddleLeft }, 0, 1);
        _phoneBox.Dock = DockStyle.Fill;
        _phoneBox.PlaceholderText = "+48123456789";
        grid.Controls.Add(_phoneBox, 1, 1);

        var save = new Button { Text = "Сохранить настройки", Dock = DockStyle.Fill };
        save.Click += (_, _) => SaveAllSettings();
        grid.Controls.Add(save, 3, 1);

        var hint = new Label
        {
            Text = "При первом входе приложение откроет консоль Telegram: там нужно ввести код из Telegram. После создания telegram_book.session всё будет работать из окна.",
            Dock = DockStyle.Fill,
            AutoSize = false,
        };
        grid.SetColumnSpan(hint, 4);
        grid.Controls.Add(hint, 0, 2);
        return group;
    }

    private Control BuildPostsPanel()
    {
        var group = new GroupBox { Text = "Посты-оглавления t.me", Dock = DockStyle.Fill };
        _postsBox.Dock = DockStyle.Fill;
        _postsBox.Multiline = true;
        _postsBox.ScrollBars = ScrollBars.Vertical;
        _postsBox.Text = "https://t.me/bibi_yatagan/46\r\nhttps://t.me/bibi_yatagan/69\r\nhttps://t.me/bibi_yatagan/105\r\nhttps://t.me/bibi_yatagan/155";
        group.Controls.Add(_postsBox);
        return group;
    }

    private Control BuildBookPanel()
    {
        var group = new GroupBox { Text = "Сборка EPUB", Dock = DockStyle.Fill };
        var grid = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 6, Padding = new Padding(8) };
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 110));
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 95));
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 90));
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 145));
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 145));
        group.Controls.Add(grid);

        grid.Controls.Add(new Label { Text = "Название", Dock = DockStyle.Fill, TextAlign = System.Drawing.ContentAlignment.MiddleLeft }, 0, 0);
        _titleBox.Dock = DockStyle.Fill;
        _titleBox.Text = "Охотник хочет спокойной жизни";
        grid.Controls.Add(_titleBox, 1, 0);

        grid.Controls.Add(new Label { Text = "Тест глав", Dock = DockStyle.Fill, TextAlign = System.Drawing.ContentAlignment.MiddleLeft }, 2, 0);
        _limitBox.Dock = DockStyle.Fill;
        _limitBox.Minimum = 1;
        _limitBox.Maximum = 1000;
        _limitBox.Value = 5;
        grid.Controls.Add(_limitBox, 3, 0);

        _testButton.Text = "Тест EPUB";
        _testButton.Dock = DockStyle.Fill;
        _testButton.Click += async (_, _) => await BuildEpubAsync(test: true);
        grid.Controls.Add(_testButton, 4, 0);

        _fullButton.Text = "Вся книга EPUB";
        _fullButton.Dock = DockStyle.Fill;
        _fullButton.Click += async (_, _) => await BuildEpubAsync(test: false);
        grid.Controls.Add(_fullButton, 5, 0);
        return group;
    }

    private Control BuildLogPanel()
    {
        var group = new GroupBox { Text = "Лог", Dock = DockStyle.Fill };
        _logBox.Dock = DockStyle.Fill;
        _logBox.Multiline = true;
        _logBox.ScrollBars = ScrollBars.Both;
        _logBox.ReadOnly = true;
        _logBox.Font = new System.Drawing.Font("Consolas", 10);
        group.Controls.Add(_logBox);
        return group;
    }

    private Control BuildBottomPanel()
    {
        var panel = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.RightToLeft };

        var openFolder = new Button { Text = "Открыть папку", Width = 130, Height = 32 };
        openFolder.Click += (_, _) => OpenFolder();
        panel.Controls.Add(openFolder);

        _collectButton.Text = "Собрать ссылки";
        _collectButton.Width = 145;
        _collectButton.Height = 32;
        _collectButton.Click += async (_, _) => await CollectLinksAsync();
        panel.Controls.Add(_collectButton);

        var save = new Button { Text = "Сохранить", Width = 120, Height = 32 };
        save.Click += (_, _) => SaveAllSettings();
        panel.Controls.Add(save);
        return panel;
    }

    private void ChooseFolder()
    {
        using var dialog = new FolderBrowserDialog();
        dialog.SelectedPath = Directory.Exists(_folderBox.Text) ? _folderBox.Text : Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
        if (dialog.ShowDialog(this) == DialogResult.OK)
            _folderBox.Text = dialog.SelectedPath;
    }
}
