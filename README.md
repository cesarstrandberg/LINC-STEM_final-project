I started simple by using a trend strategy, long if the price was above its 50 day moving average and if not I shorted. I now had a fixed position of 1 unit for each asset.
This strategy made my outputs have a low sharpe ratio of 0.08 in sample and 0.24 out of sample. The results also displayed that some assets had higher volatility and that it was precisely those that stood for the risk.  

I was now aware of the risk, and therefore used volatility scaling, my code calculates how much each asset's price moves per day over the last 100 days and divides the position by that. That had a big impact and got me results of 0.69 in sample and 0.38 out of sample. 

I tried to get even better results by taking the average of lookbacks that checked 10, 20, 50, 100 and 200 days. My results got more robust since I didn't lock myself to e.g just the 10 day window. That seems to have made an impact since the sharpe in sample became 0.68 and out of sample 0.5.

I also made it so that the days closer to today weigh more than older dates. Now the positions get smaller faster when the market gets nervous. I chose a middle option where in sample was 0.73 and out of sample 0.46.