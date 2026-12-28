# SimpleCrosshair Game Bar prototype

This standalone Xbox Game Bar widget draws one green dot. It does not use the Python tray app, game hooks, or injection. DayZ exclusive fullscreen is not verified yet.

## Build and test locally

1. Use Visual Studio 2022 with the UWP development tools and Windows SDK `10.0.19041.0`. Xbox Game Bar must be installed for testing.
2. Open `SimpleCrosshair.GameBar.csproj`, select **Debug | x64**, restore NuGet packages, and build. From a Visual Studio Developer Command Prompt you can also run:

   ```bat
   MSBuild SimpleCrosshair.GameBar.csproj /restore /p:Configuration=Debug /p:Platform=x64 /p:GenerateAppxPackageOnBuild=true
   ```

   The unsigned test MSIX is written to `AppPackages/`. Use the Visual Studio Developer Command Prompt rather than a shell that strips Windows environment variables such as `PROCESSOR_ARCHITECTURE`.

3. Use Visual Studio's local development deployment on a machine configured for it. The project does not produce a signed distribution package by default.
4. Open **Win + G**, choose **SimpleCrosshair**, and pin it. Enable app tracking for the widget and turn on click-through when ready to play.
5. With Game Bar open, use **Center on screen** to ask Game Bar to center the widget. With Game Bar closed, the dot is shown only when the pinned widget is visible and Game Bar reports an active game named `DayZ`. The widget stays pinned when the dot is hidden.

Game Bar controls placement. A successful center request does not guarantee exact alignment. The DayZ target name and placement still need to be verified in-game.

Test only where overlays are permitted. Confirm the game stays in true exclusive fullscreen while the pinned dot is visible. The game's Fullscreen label alone does not distinguish it from Windows-optimized fullscreen.

See Microsoft's [Game Bar widget sample](https://github.com/microsoft/XboxGameBarSamples), [local testing guide](https://learn.microsoft.com/en-us/xbox/game-bar/guide/testing-debugging), and [fullscreen limitations](https://learn.microsoft.com/en-us/xbox/game-bar/known-issues).
