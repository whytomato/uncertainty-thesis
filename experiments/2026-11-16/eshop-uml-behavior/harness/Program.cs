using System.Text.Json;
using System.Reflection;
using eShop.Ordering.Domain.AggregatesModel.OrderAggregate;

// This adapter invokes unmodified original domain methods. It contains no transition table.
Order order = null;
var methods = typeof(Order).GetMethods(BindingFlags.Public | BindingFlags.Instance)
    .Where(m => m.Name.StartsWith("Set") && (m.Name.EndsWith("Status") || m.Name.EndsWith("StockIsRejected")))
    .OrderBy(m => m.Name).ToDictionary(m => m.Name);
string line;
while ((line = Console.ReadLine()) != null)
{
    using var command = JsonDocument.Parse(line);
    var op = command.RootElement.GetProperty("op").GetString();
    if (op == "alphabet")
    {
        Console.WriteLine(JsonSerializer.Serialize(methods.Keys.Append("Read")));
        continue;
    }
    if (op == "reset")
    {
        order = new Order("model-user", "Model User", new Address("1 Model St", "City", "State", "Test", "00000"),
            1, "XXXXXXXXXXXX0005", "000", "Model User", new DateTime(2029, 12, 31));
        order.AddOrderItem(1, "Model Product", 10m, 0m, "", 2);
        Console.WriteLine(JsonSerializer.Serialize(new { status = order.OrderStatus.ToString() }));
        continue;
    }
    if (order == null) throw new InvalidOperationException("reset required");
    var before = order.OrderStatus.ToString();
    // Drain the event buffer at the observation boundary. No event handler is simulated.
    order.ClearDomainEvents();
    string exception = null;
    string message = null;
    if (op != "Read")
    {
        var method = methods[op];
        object[] argsForMethod = method.GetParameters().Length == 0 ? null : new object[] { new int[] { 1 } };
        try { method.Invoke(order, argsForMethod); }
        catch (TargetInvocationException e) when (e.InnerException is eShop.Ordering.Domain.Exceptions.OrderingDomainException)
        { exception = e.InnerException.GetType().Name; message = e.InnerException.Message; }
    }
    Console.WriteLine(JsonSerializer.Serialize(new {
        before, input = op, status = order.OrderStatus.ToString(), exception, message,
        events = order.DomainEvents?.Select(e => e.GetType().Name).ToArray() ?? Array.Empty<string>(),
        description = order.Description, itemCount = order.OrderItems.Count, total = order.GetTotal()
    }));
}
