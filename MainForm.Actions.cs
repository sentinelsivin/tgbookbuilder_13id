using System.Diagnostics;
using System.Text;
using System.Windows.Forms;

namespace TGBookBuilderDesktop;

public sealed partial class MainForm
{
    private async Task CollectLinksAsync()
    {
        SaveAllSettings();
        EnsureRequiredFile("collect_book.py");

        var collectScript = Path.Combine(ScriptsDir, "collect_book.py");
        var sessionPath = Path.Combine(DataDir, "telegram_book.session");
        if (!File.Exists(sessionPath))
        {
            Log("Сессия Telegram ещё не создана. Открываю консоль для первого входа.");
            Log("В консоли введи код из Telegram. После завершения можно снова пользоваться кнопками в окне.");
            StartConsole($"\"{PythonPath}\" \"{collectScript}\" --posts posts.txt --output collected_links.csv");
            return;
        }

        await RunProcessAsync(PythonPath, $"\"{collectScript}\" --posts posts.txt --output collected_links.csv");
    }

    private async Task BuildEpubAsync(bool test)
    {
        SaveAllSettings();
        EnsureRequiredFile("build_epub_from_links.py");
        EnsureRequiredDataFile("collected_links.csv");

        var epubScript = Path.Combine(ScriptsDir, "build_epub_from_links.py");
        var title = EscapeArg(_titleBox.Text.Trim());
        if (test)
        {
            var limit = (int)_limitBox.Value;
            await RunProcessAsync(PythonPath, $"\"{epubScript}\" --links collected_links.csv --output test.epub --limit {limit} --title {title}");
        }
        else
        {
            await RunProcessAsync(PythonPath, $"\"{epubScript}\" --links collected_links.csv --output book.epub --title {title}");
        }
    }

    private async Task RunProcessAsync(string fileName, string arguments)
    {
        ToggleButtons(false);
        Log($"> {fileName} {arguments}");
        try
        {
            var psi = new ProcessStartInfo
            {
                FileName = fileName,
                Arguments = arguments,
                WorkingDirectory = DataDir,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false,
                CreateNoWindow = true,
                StandardOutputEncoding = Encoding.UTF8,
                StandardErrorEncoding = Encoding.UTF8,
            };
            psi.Environment["PYTHONUTF8"] = "1";

            using var p = new Process { StartInfo = psi, EnableRaisingEvents = true };
            p.OutputDataReceived += (_, e) => { if (e.Data is not null) Log(e.Data); };
            p.ErrorDataReceived += (_, e) => { if (e.Data is not null) Log(e.Data); };
            p.Start();
            p.BeginOutputReadLine();
            p.BeginErrorReadLine();
            await p.WaitForExitAsync();
            Log(p.ExitCode == 0 ? "Готово." : $"Процесс завершился с ошибкой: {p.ExitCode}");
        }
        catch (Exception ex)
        {
            Log("Ошибка запуска: " + ex.Message);
        }
        finally
        {
            ToggleButtons(true);
        }
    }

    private void StartConsole(string command)
    {
        var psi = new ProcessStartInfo
        {
            FileName = "cmd.exe",
            Arguments = "/k " + command,
            WorkingDirectory = DataDir,
            UseShellExecute = true,
        };
        Process.Start(psi);
    }

    private void EnsureRequiredFile(string fileName)
    {
        var path = Path.Combine(ScriptsDir, fileName);
        if (!File.Exists(path))
            throw new FileNotFoundException($"В папке codebase нет файла {fileName}", path);
    }

    private void EnsureRequiredDataFile(string fileName)
    {
        var path = Path.Combine(DataDir, fileName);
        if (!File.Exists(path))
            throw new FileNotFoundException($"В папке data нет файла {fileName}", path);
    }

    private void OpenFolder()
    {
        var folder = Directory.Exists(DataDir) ? DataDir : RootDir;
        if (Directory.Exists(folder))
            Process.Start(new ProcessStartInfo { FileName = folder, UseShellExecute = true });
    }

    private void ToggleButtons(bool enabled)
    {
        _collectButton.Enabled = enabled;
        _testButton.Enabled = enabled;
        _fullButton.Enabled = enabled;
    }

    private void Log(string message)
    {
        if (InvokeRequired)
        {
            BeginInvoke(() => Log(message));
            return;
        }
        _logBox.AppendText(message + Environment.NewLine);
    }

    private static string NormalizeLines(string text)
    {
        var lines = text.Replace("\r\n", "\n").Replace("\r", "\n")
            .Split('\n')
            .Select(x => x.Trim())
            .Where(x => x.Length > 0);
        return string.Join(Environment.NewLine, lines) + Environment.NewLine;
    }

    private static string EscapeArg(string value)
    {
        return "\"" + value.Replace("\\", "\\\\").Replace("\"", "\\\"") + "\"";
    }
}
