namespace Menu.Background
{
    public interface IMenuBackground
    {
        void SetTab(MenuTab tab);
        void SetSearching(bool isSearching);
        void TriggerMatchFound();
    }
}
