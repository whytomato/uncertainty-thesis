using eShop.Catalog.API.Infrastructure;
using eShop.Catalog.API.IntegrationEvents;
using eShop.Catalog.API.IntegrationEvents.EventHandling;
using eShop.Catalog.API.IntegrationEvents.Events;
using eShop.Catalog.API.Model;
using eShop.EventBus.Events;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Logging.Abstractions;

// Executes upstream handlers and entity methods unchanged. EF InMemory replaces
// PostgreSQL, and CapturedEvents replaces the external outbox/broker boundary.
// This characterizes local semantics, not concurrent database behavior.
static void Check(bool condition, string message)
{
    if (!condition) throw new Exception(message);
}

static TestContext NewContext() => new(new DbContextOptionsBuilder<CatalogContext>()
    .UseInMemoryDatabase(Guid.NewGuid().ToString()).Options);

static OrderStatusChangedToAwaitingValidationIntegrationEventHandler Validator(TestContext db, CapturedEvents events)
    => new(db, events, NullLogger<OrderStatusChangedToAwaitingValidationIntegrationEventHandler>.Instance);

static OrderStatusChangedToPaidIntegrationEventHandler PaidHandler(TestContext db)
    => new(db, NullLogger<OrderStatusChangedToPaidIntegrationEventHandler>.Instance);

await using (var db = NewContext())
{
    var events = new CapturedEvents();
    await Validator(db, events).Handle(new(1, [new(999, 1)]));
    Check(events.Published.Single() is OrderStockConfirmedIntegrationEvent, "Missing product did not produce observed stock confirmation");
    Console.WriteLine("PASS missing product is confirmed by upstream validator (observed defect)");
}

await using (var db = NewContext())
{
    db.CatalogItems.Add(new("synthetic product") { Id = 1, AvailableStock = 2 });
    await db.SaveChangesAsync();
    var events = new CapturedEvents();
    await Validator(db, events).Handle(new(2, [new(1, 3)]));
    Check(events.Published.Single() is OrderStockRejectedIntegrationEvent, "Known insufficient stock must be rejected");
    Console.WriteLine("PASS known insufficient stock is rejected (control)");
}

await using (var db = NewContext())
{
    var product = new CatalogItem("synthetic product") { Id = 1, AvailableStock = 5 };
    db.CatalogItems.Add(product);
    await db.SaveChangesAsync();
    var events = new CapturedEvents();
    var validator = Validator(db, events);
    await validator.Handle(new(3, [new(1, 4)]));
    await validator.Handle(new(4, [new(1, 4)]));
    Check(events.Published.Count(e => e is OrderStockConfirmedIntegrationEvent) == 2, "Both validations must observe stock without reservations");
    Check(product.AvailableStock == 5, "Validation unexpectedly reserved stock");
    await PaidHandler(db).Handle(new(3, [new(1, 4)]));
    Check(product.AvailableStock == 1, "First paid event should remove 4 units");
    await PaidHandler(db).Handle(new(4, [new(1, 4)]));
    Check(product.AvailableStock == 0, "Second paid event should silently remove only the remaining unit");
    Console.WriteLine("PASS two validations confirm 8 units from stock 5; both paid handlers finish (observed defect)");
}

await using (var db = NewContext())
{
    var product = new CatalogItem("synthetic product") { Id = 1, AvailableStock = 10 };
    db.CatalogItems.Add(product);
    await db.SaveChangesAsync();
    var eventToReplay = new OrderStatusChangedToPaidIntegrationEvent(5, [new(1, 2)]);
    var handler = PaidHandler(db);
    await handler.Handle(eventToReplay);
    await handler.Handle(eventToReplay);
    Check(product.AvailableStock == 6, "Replaying same event did not produce observed duplicate decrement");
    Console.WriteLine("PASS identical paid event decrements stock twice (handler-level observation)");
}
Console.WriteLine("RESULT 4/4 component cases passed; no HTTP server, PostgreSQL or RabbitMQ was started.");

sealed class CapturedEvents : ICatalogIntegrationEventService
{
    public List<IntegrationEvent> Published { get; } = [];
    public Task SaveEventAndCatalogContextChangesAsync(IntegrationEvent evt) => Task.CompletedTask;
    public Task PublishThroughEventBusAsync(IntegrationEvent evt)
    {
        Published.Add(evt);
        return Task.CompletedTask;
    }
}

sealed class TestContext : CatalogContext
{
    [System.Diagnostics.CodeAnalysis.SetsRequiredMembers]
    public TestContext(DbContextOptions<CatalogContext> options)
        : base(options, new ConfigurationBuilder().Build())
    {
        CatalogItems = Set<CatalogItem>();
        CatalogBrands = Set<CatalogBrand>();
        CatalogTypes = Set<CatalogType>();
    }

    protected override void OnModelCreating(ModelBuilder builder)
    {
        base.OnModelCreating(builder);
        // The in-memory provider cannot store Pgvector. Embeddings are not read
        // by either stock handler and are outside these tests.
        builder.Entity<CatalogItem>().Ignore(item => item.Embedding);
    }
}
