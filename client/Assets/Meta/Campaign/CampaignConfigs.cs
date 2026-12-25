using Shared;

namespace Meta
{
    public interface ICampaignConfigs : IBackendProjection<CampaignConfigOptions>
    {
    }

    public class CampaignConfigs : BackendProjection<CampaignConfigOptions>, ICampaignConfigs
    {
    }
}
