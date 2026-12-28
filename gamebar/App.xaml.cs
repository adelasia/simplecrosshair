using Microsoft.Gaming.XboxGameBar;
using Windows.ApplicationModel.Activation;
using Windows.UI.Xaml;
using Windows.UI.Xaml.Controls;

namespace SimpleCrosshair.GameBar
{
    sealed partial class App : Application
    {
        private XboxGameBarWidget widget;

        public App()
        {
            InitializeComponent();
            Suspending += (sender, args) => widget = null;
        }

        protected override void OnActivated(IActivatedEventArgs args)
        {
            if (args.Kind != ActivationKind.Protocol ||
                !(args is IProtocolActivatedEventArgs protocol) ||
                protocol.Uri.Scheme != "ms-gamebarwidget" ||
                !(args is XboxGameBarWidgetActivatedEventArgs activation) ||
                !activation.IsLaunchActivation)
            {
                return;
            }

            var window = Window.Current;
            var frame = new Frame();
            window.Content = frame;

            var activeWidget = new XboxGameBarWidget(activation, window.CoreWindow, frame);
            widget = activeWidget;
            window.Closed += (sender, eventArgs) =>
            {
                (frame.Content as CrosshairPage)?.Detach();
                if (widget == activeWidget)
                    widget = null;
            };
            frame.Navigate(typeof(CrosshairPage), activeWidget);
            window.Activate();
        }
    }
}
