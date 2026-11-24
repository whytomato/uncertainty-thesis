global using System;
global using System.Linq;
global using System.Threading;
global using System.Threading.Tasks;
global using System.Collections.Generic;
namespace MediatR { public interface INotification {} }

public static class CandidateOrderCheck {
    public static object Run(string id,int side,string status,string action) {
        var order = new Order("review-"+id+side,"Review",new Address("Test","Test","Test","Test","0"),
            1,"fixture","fixture","Review",new DateTime(2030,1,1));
        order.AddOrderItem(7,"Independent product",13m,0m,"",3);
        if (status=="Cancelled") { order.SetCancelledStatus(); }
        else {
            var path = new Action[]{ order.SetAwaitingValidationStatus,order.SetStockConfirmedStatus,
                order.SetPaidStatus,order.SetShippedStatus };
            foreach (var step in path) {
                if (order.OrderStatus.ToString()==status) break;
                step();
            }
        }
        if (order.OrderStatus.ToString()!=status) throw new InvalidOperationException("Failed to prepare "+status);
        order.ClearDomainEvents();
        string error=null;
        try { typeof(Order).GetMethod(action).Invoke(order,null); }
        catch (System.Reflection.TargetInvocationException e) when (e.InnerException is OrderingDomainException) {
            error=e.InnerException.GetType().Name;
        }
        return new {id,side,before=status,after=order.OrderStatus.ToString(),output=new {
            events=order.DomainEvents.Select(x=>x.GetType().Name).ToArray(),exception=error}};
    }
}
