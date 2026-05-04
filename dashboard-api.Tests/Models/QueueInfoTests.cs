using DashboardApi.Models;

namespace DashboardApi.Tests.Models;

public class QueueInfoTests
{
    [Theory]
    [InlineData(5, 3, 8)]
    [InlineData(0, 0, 0)]
    [InlineData(100, 50, 150)]
    public void MessagesTotal_IsSumOfReadyAndUnacknowledged(int ready, int unacked, int expectedTotal)
    {
        var info = new QueueInfo { MessagesReady = ready, MessagesUnacknowledged = unacked };

        Assert.Equal(expectedTotal, info.MessagesTotal);
    }
}
