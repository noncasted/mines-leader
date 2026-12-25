using Infrastructure;
using Shared;

namespace Cluster.Configs;

public interface ICampaignConfig : IAddressableState<CampaignConfigOptions>
{
}

public class CampaignConfigState(AddressableStateUtils utils)
    : AddressableState<CampaignConfigOptions>(utils), ICampaignConfig
{
}
