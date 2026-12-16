# Week 6 – second tool: JMT (owner: B)

Goal: model the cafeteria and the printer in JMT and compare with our Python results (report section 8).

1. Install JMT (Java Modelling Tools, jmt.sourceforge.net) and open **JSIMgraph**.
2. Cafeteria: Source (exponential interarrival, rate 2/min, i.e. mean 0.5) → Queue station
   (3 servers, exponential service mean 1.2, infinite capacity, FCFS) → Sink.
3. Printer (same model file, second class or second chain): Source (rate 0.4) → Queue station
   (1 server, exponential mean 2, **finite capacity 10, drop rule**) → Sink.
4. Performance indices: response time, queue time, number of customers, utilisation, drop rate.
   Confidence level 95%, max relative error 3%.
5. Run, save the model as `jmt/cafeteria_printer.jsimg`, take a screenshot of the model and of the results.
6. Fill Table "Python vs JMT" in `report/sections/08_tools.tex` and write the comparison of effort:
   time to build, what JMT cannot do easily (time-varying λ(t), timetable, movements between locations).

Reference values (from `results/w3_queues.json`): cafeteria Wq ≈ 1.294 min, ρ = 0.8;
printer P(reject) ≈ 0.0235, W ≈ 7.59 min.
