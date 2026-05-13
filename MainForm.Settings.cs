using System.Text;
using System.Text.Json;
using System.Windows.Forms;

namespace TGBookBuilderDesktop;

public sealed partial class MainForm
{
    private const string SettingsFileName = "tg_book_builder_ui_settings.json";

    private void SaveAllSettings()
    {
        Directory.CreateDirectory(DataDir);
        File.WriteAllText(Path.Combine(DataDir, "posts.txt"), NormalizeLines(_postsBox.Text), Encoding.UTF8);

        if (!string.IsNullOrWhiteSpace(_apiIdBox.Text))
            File.WriteAllText(Path.Combine(DataDir, "api_id.txt"), _apiIdBox.Text.Trim(), Encoding.UTF8);
        if (!string.IsNullOrWhiteSpace(_apiHashBox.Text))
            File.WriteAllText(Path.Combine(DataDir, "api_hash.txt"), _apiHashBox.Text.Trim(), Encoding.UTF8);
        if (!string.IsNullOrWhiteSpace(_phoneBox.Text))
            File.WriteAllText(Path.Combine(DataDir, "phone.txt"), _phoneBox.Text.Trim(), Encoding.UTF8);

        var settings = new UiSettings(RootDir, _apiIdBox.Text, _apiHashBox.Text, _phoneBox.Text, _titleBox.Text, _postsBox.Text, (int)_limitBox.Value);
        File.WriteAllText(SettingsFileName, JsonSerializer.Serialize(settings, new JsonSerializerOptions { WriteIndented = true }), Encoding.UTF8);
        Log("Настройки сохранены.");
    }

    private void LoadSettings()
    {
        try
        {
            if (File.Exists(SettingsFileName))
            {
                var s = JsonSerializer.Deserialize<UiSettings>(File.ReadAllText(SettingsFileName, Encoding.UTF8));
                if (s is not null)
                {
                    if (!string.IsNullOrEmpty(s.RootDir)) _folderBox.Text = s.RootDir;
                    _apiIdBox.Text = s.ApiId;
                    _apiHashBox.Text = s.ApiHash;
                    _phoneBox.Text = s.Phone;
                    _titleBox.Text = s.Title;
                    _postsBox.Text = s.Posts;
                    _limitBox.Value = Math.Clamp(s.TestLimit, 1, 1000);
                    return;
                }
            }

            LoadFieldFromDataDir("api_id.txt", _apiIdBox);
            LoadFieldFromDataDir("api_hash.txt", _apiHashBox);
            LoadFieldFromDataDir("phone.txt", _phoneBox);
            var postsPath = Path.Combine(DataDir, "posts.txt");
            if (File.Exists(postsPath)) _postsBox.Text = File.ReadAllText(postsPath, Encoding.UTF8);
        }
        catch (Exception ex)
        {
            Log("Не удалось загрузить настройки: " + ex.Message);
        }
    }

    private void LoadFieldFromDataDir(string fileName, TextBox box)
    {
        var path = Path.Combine(DataDir, fileName);
        if (File.Exists(path)) box.Text = File.ReadAllText(path, Encoding.UTF8).Trim();
    }

    private sealed record UiSettings(string RootDir, string ApiId, string ApiHash, string Phone, string Title, string Posts, int TestLimit);
}
