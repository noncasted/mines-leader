using Internal;

namespace GamePlay.Cards
{
    public static class CardServicesExtensions
    {
        public static IScopeBuilder AddCardServices(this IScopeBuilder builder)
        {
            builder.Register<CardFactory>();

            builder.Register<CardsPointer>()
                   .As<ICardsPointer>()
                   .As<IScopeSetup>();

            builder.Register<CardResourceFloatingText>()
                   .As<ICardResourceFloatingText>();

            builder.Register<BloodhoundFeedback>().As<IBloodhoundFeedback>();
            builder.Register<ZipZapFeedback>().As<IZipZapFeedback>();
            builder.AddAllCardActionSyncs();
            builder.Register<CardActionSyncDispatcher>()
                   .As<ICardActionSyncDispatcher>()
                   .As<IScopeSetup>();

            return builder;
        }
    }
}