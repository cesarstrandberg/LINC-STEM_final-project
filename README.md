# Idea
I started simple by using a trend strategy, long if the price was above its 50 day moving average and if not I shorted. I now had a fixed position of 1 unit for each asset.
This strategy made my outputs have a low sharpe ratio of 0.08 in sample and 0.24 out of sample. The results also displayed that some assets had higher volatility and that it was precisely those that stood for the risk.  

I was now aware of the risk, and therefore used volatility scaling, my code calculates how much each asset's price moves per day over the last 100 days and divides the position by that. That had a big impact and got me results of 0.69 in sample and 0.38 out of sample. 

I tried to get even better results by taking the average of lookbacks that checked 10, 20, 50, 100 and 200 days. My results got more robust since I didn't lock myself to e.g just the 10 day window. That seems to have made an impact since the sharpe in sample became 0.68 and out of sample 0.5.

I also made it so that the days closer to today weigh more than older dates. Now the positions get smaller faster when the market gets nervous. I chose a middle option where in sample was 0.73 and out of sample 0.46.

## How I tested it
I used the train file to build the strategy and kept open_validation (2023) as my out of sample test. When I calculated the positions for 2023 I put train and validation together first. Otherwise the 200 day avg would not have enough data at the start of the year and afterward I only looked at the days of 2023. When I changed something I ran the strategy file and compared the sharpe in and out of sample. I checked the position bias to be assured that the strategy wasn't just long all the time and made money because the market went up. After the machine learning workshop I found linear regression interesting, so I tried it (ml_test.py) to see if it could weigh the five lookbacks better than just taking the average. I only trained it on the train data. In sample it got 0.78, which is a bit better than my 0.73, but out of sample it got 0.38, so it didn't beat my 0.46. It mostly learned noise from the training data, so I kept the simple average.

## When it might fail
So, a trend strategy makes a profit when the price moves in one direction for a while, therefore it struggesl when that don't occur. I looked at A10 and A06 in the open validation period (2023) to investigate. 

The first problem is a sideways market. A06 fell during the spring but then moved back and forth around 130 to 135 during the summer and autumn. The price kept crossing the moving averages, so the signal kept changing and the strategy lost a little money every month from August. A06 had a sharpe of 0.66 in sample but -1.64 out of sample.

The second problem is fast reversals. A10 fell steadily during 2023 and my strategy was short almost the whole year, which worked well. But in December the price went up about 10% and the strategy was still short, so it lost more that month than in any other. The 100 and 200 day averages were still far above the price after a whole year of falling, so the signal never turned long before the year ended. On top of that the position is traded two days after the signal. This is the trade-off with the lookbacks: long windows give fewer false signals and less trading, but they react slowly when the trend turns.

I also noticed that the sharpe per asset changed a lot between in sample and out of sample. For example, A01 went from -0.66 to 0.48 and A14 from 0.19 to 1.27, and only A11 was good in both. The open validation is only one year, so the result for a single asset is very random. That is why I kept all 15 assets instead of removing the bad ones, since that would just fit the strategy to 2023. The strategy depends on there being trends in at least some of the assets, so a period where most of the market moves sideways or keeps turning would give a bad result.

### Use of AI
I used Claude as a teacher during the project. It explained things I didn't understand, like volatility scaling and how to avoid look-ahead, and helped me make charts to look at A06 and A10. After the machine learning workshop it helped me implement the linear regression test in ml_test.py. It also helped me clean up the code, write the comments and give feedback on the README, but the strategy idea and the testing were done by me step by step.