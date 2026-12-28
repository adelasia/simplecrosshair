using System;
using System.Diagnostics;
using System.Threading.Tasks;
using Microsoft.Gaming.XboxGameBar;
using Windows.UI.Core;
using Windows.UI.Xaml;
using Windows.UI.Xaml.Controls;
using Windows.UI.Xaml.Navigation;

namespace SimpleCrosshair.GameBar
{
    public sealed partial class CrosshairPage : Page
    {
        private XboxGameBarWidget widget;
        private XboxGameBarAppTargetTracker tracker;
        private bool subscribed;
        private bool centering;

        public CrosshairPage()
        {
            InitializeComponent();
            Loaded += (sender, args) => Attach();
            Unloaded += (sender, args) => Detach();
        }

        protected override void OnNavigatedTo(NavigationEventArgs args)
        {
            widget = (XboxGameBarWidget)args.Parameter;
        }

        protected override void OnNavigatedFrom(NavigationEventArgs args)
        {
            Detach();
            widget = null;
        }

        private void Attach()
        {
            if (widget == null || subscribed)
                return;

            subscribed = true;
            widget.GameBarDisplayModeChanged += OnWidgetChanged;
            widget.VisibleChanged += OnWidgetChanged;
            try
            {
                tracker = new XboxGameBarAppTargetTracker(widget);
                tracker.TargetChanged += OnTargetChanged;
                tracker.SettingChanged += OnTargetChanged;
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"Game Bar tracking setup failed: {ex.Message}");
            }

            Refresh();
        }

        internal void Detach()
        {
            Dot.Visibility = Visibility.Collapsed;
            Controls.Visibility = Visibility.Collapsed;
            if (!subscribed)
                return;

            subscribed = false;
            widget.GameBarDisplayModeChanged -= OnWidgetChanged;
            widget.VisibleChanged -= OnWidgetChanged;
            if (tracker != null)
            {
                tracker.TargetChanged -= OnTargetChanged;
                tracker.SettingChanged -= OnTargetChanged;
                tracker = null;
            }
        }

        private async void OnWidgetChanged(XboxGameBarWidget sender, object args)
        {
            await Dispatcher.RunAsync(CoreDispatcherPriority.Normal, () =>
            {
                if (subscribed && sender == widget)
                    Refresh();
            });
        }

        private async void OnTargetChanged(XboxGameBarAppTargetTracker sender, object args)
        {
            await Dispatcher.RunAsync(CoreDispatcherPriority.Normal, () =>
            {
                if (subscribed && sender == tracker)
                    Refresh();
            });
        }

        private void Refresh()
        {
            bool showDot = false;
            bool showControls = false;
            try
            {
                var mode = widget.GameBarDisplayMode;
                showControls = mode == XboxGameBarDisplayMode.Foreground;
                bool enabled = tracker?.Setting == XboxGameBarAppTargetSetting.Enabled;
                var target = enabled ? tracker.GetTarget() : null;
                bool dayz = target != null && target.IsGame &&
                    string.Equals(target.DisplayName, "DayZ", StringComparison.OrdinalIgnoreCase);
                Debug.WriteLine($"Game Bar: target={target?.DisplayName}; game={target?.IsGame}; tracking={enabled}; mode={mode}");
                showDot = dayz && widget.Visible && widget.Pinned && mode == XboxGameBarDisplayMode.PinnedOnly;
                StatusText.Text = tracker == null ? "App tracking unavailable" :
                    !enabled ? "Enable app tracking in Game Bar settings" :
                    dayz ? "DayZ detected" :
                    target == null ? "Waiting for DayZ" : $"Detected: {target.DisplayName}";
            }
            catch (Exception ex)
            {
                StatusText.Text = "Game Bar state unavailable";
                Debug.WriteLine($"Game Bar state unavailable: {ex.Message}");
            }

            bool enteringPlay = showDot && Dot.Visibility != Visibility.Visible;
            Dot.Visibility = showDot ? Visibility.Visible : Visibility.Collapsed;
            Controls.Visibility = showControls ? Visibility.Visible : Visibility.Collapsed;
            if (enteringPlay)
                _ = CenterAsync(false);
        }

        private async void OnCenterClick(object sender, RoutedEventArgs args)
        {
            await CenterAsync(true);
        }

        private async Task CenterAsync(bool manual)
        {
            if (!subscribed || centering)
                return;

            centering = true;
            var activeWidget = widget;
            try
            {
                await activeWidget.CenterWindowAsync();
                if (manual && subscribed && activeWidget == widget)
                    StatusText.Text = "Center requested. Check the dot after closing Game Bar.";
            }
            catch (Exception ex)
            {
                if (manual && subscribed && activeWidget == widget)
                    StatusText.Text = "Game Bar could not center the widget";
                Debug.WriteLine($"Game Bar could not center the widget: {ex.Message}");
            }
            finally
            {
                centering = false;
            }
        }
    }
}
