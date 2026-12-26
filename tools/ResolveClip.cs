using System.Text.Json;

if (args.Length != 3)
{
    Console.Error.WriteLine("Expected catalog.json model clip");
    return 2;
}

using var document = JsonDocument.Parse(File.ReadAllBytes(args[0]));
var catalog = document.RootElement;
if (catalog.GetProperty("version").GetInt32() != 1)
    throw new InvalidDataException("Expected clip catalog version 1.");

var entries = catalog.GetProperty("clips").EnumerateArray().ToDictionary(
    clip => (clip.GetProperty("model").GetString(), clip.GetProperty("name").GetString()));
if (!entries.TryGetValue((args[1], args[2]), out var entry))
{
    Console.Error.WriteLine($"Unknown clip {args[1]}/{args[2]}");
    return 1;
}

Console.WriteLine(entry);
return 0;
