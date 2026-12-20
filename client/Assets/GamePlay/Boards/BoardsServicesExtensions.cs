using Internal;

namespace GamePlay.Boards
{
    public static class BoardsServicesExtensions
    {
        public static IScopeBuilder AddBoardServices(this IScopeBuilder builder)
        {
            builder.Register<CellMultipleOpenAction>()
                   .As<ICellMultipleOpenAction>();

            builder.Register<CellsSelection>()
                   .As<ICellsSelection>();

            builder.Register<BoardsReveal>()
                   .As<IBoardsReveal>();

            return builder.AddBoardInteractions();
        }

        public static IScopeBuilder AddBoardInteractions(this IScopeBuilder builder)
        {
            builder.Register<CellFlagAction>()
                   .As<ICellFlagAction>();

            builder.Register<CellOpenAction>()
                   .As<ICellOpenAction>();

            builder.Register<BoardCellsAnimator>()
                   .As<IBoardCellsAnimator>();

            builder.Register<BoardActions>()
                   .As<IBoardActions>();

            return builder;
        }
    }
}