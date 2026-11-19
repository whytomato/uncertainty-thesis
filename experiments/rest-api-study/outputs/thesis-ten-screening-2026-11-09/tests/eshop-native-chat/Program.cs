using System.Security.Claims;
using System.Text.Json;
using Microsoft.AspNetCore.Components.Authorization;
using Microsoft.AspNetCore.Components.Server;
using Microsoft.Extensions.AI;
using Microsoft.Extensions.Logging;
using eShop.WebApp.Chatbot;
using eShop.WebApp.Services;
using eShop.WebAppComponents.Services;
using Grpc.Net.Client;
using Grpc.Core;
using Grpc.Core.Interceptors;
using OpenAI;
using System.ClientModel;
var input=JsonDocument.Parse(Console.ReadLine()!).RootElement;
var user=new ClaimsPrincipal(new ClaimsIdentity(new[]{new Claim("sub",input.GetProperty("subject").GetString()!),new Claim("name","alice")},"ActualOAuth"));
var auth=new ServerAuthenticationStateProvider();auth.SetAuthenticationState(Task.FromResult(new AuthenticationState(user)));
var http=new HttpClient(new ApiTrace()){BaseAddress=new Uri("http://localhost:5222/")};
var catalog=new CatalogService(http);
var channel=GrpcChannel.ForAddress("http://localhost:5221");
var invoker=channel.Intercept(new AuthHeader(input.GetProperty("access").GetString()!));
var basket=new BasketState(new BasketService(new eShop.Basket.API.Grpc.Basket.BasketClient(invoker)),catalog,new OrderingService(new HttpClient(){BaseAddress=new Uri("http://localhost:5224/")}),auth);
var raw=new OpenAIClient(new ApiKeyCredential(input.TryGetProperty("rejectCredential",out var reject) && reject.GetBoolean()?"intentional-invalid-local-placeholder":"research-runtime"),new OpenAIClientOptions{Endpoint=new Uri("http://127.0.0.1:47192/v1")}).GetChatClient("deepseek-flash").AsIChatClient();
using var chat=new ChatClientBuilder(raw).UseFunctionInvocation().Build();
var state=new ChatState(catalog,basket,user,new ProductImageUrlProvider(),LoggerFactory.Create(b=>{}),chat);
await state.AddUserMessageAsync(input.GetProperty("prompt").GetString()!,()=>{});
Console.WriteLine(JsonSerializer.Serialize(new {kind="native_chat_result",messages=state.Messages.Select(m=>new{role=m.Role.ToString(),text=m.Text}),basket=await basket.GetBasketItemsAsync()}));
class ApiTrace:DelegatingHandler{
 public ApiTrace():base(new HttpClientHandler()){}
 protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage r,CancellationToken c){var u=r.RequestUri!;r.RequestUri=new Uri(u+(string.IsNullOrEmpty(u.Query)?"?":"&")+"api-version=2.0");var start=DateTimeOffset.UtcNow.ToUnixTimeMilliseconds()/1000d;var result=await base.SendAsync(r,c);Console.WriteLine(JsonSerializer.Serialize(new{kind="http",method=r.Method.Method,url=r.RequestUri.ToString(),start,end=DateTimeOffset.UtcNow.ToUnixTimeMilliseconds()/1000d,status=(int)result.StatusCode,response=await result.Content.ReadAsStringAsync(c)}));return result;}
}
class AuthHeader(string token):Interceptor{
 public override AsyncUnaryCall<TResponse> AsyncUnaryCall<TRequest,TResponse>(TRequest request,ClientInterceptorContext<TRequest,TResponse> context,AsyncUnaryCallContinuation<TRequest,TResponse> continuation){var headers=new Metadata{{"authorization","Bearer "+token}};return continuation(request,new(context.Method,context.Host,context.Options.WithHeaders(headers)));}
}
