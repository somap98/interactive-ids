
## description of the project

This project is a simulated cybersecurity analyst built on Instance-Based Learning Theory (IBLT).
The analyst looks at a stream of alerts and decides to escalate or dismiss each one, only using
its memory of past alerts and what happened when it made a decision.

This project was made so that we can test a simulated cybersecurity analyst using Instance-Based Learning Theory, which
we abbreviate to IBLT. The alert flow csv dataset we are using is derived from the CIC-IDS2018 dataset.

The biggest question we wanted to answer was that whether this agent will miss more attacks when attacks are more rare
like normal humans and whether false alarms would eventually be trusted less overtime.

## all the files to download

  prepare_data.py     
  environment.py       
  agent.py            
  measures.py         
  check_environment.py
  run_experiments.py  
  make_figures.py     
  viewer.py           
  data/alert_pool.csv   

  Make sure to have all of them

  ## do these steps to run the agent

  pip install these libraries:
  pandas 2.2.2
  pyarrow 15.0.2
  matplotlib 3.8

  ideally we would then prepare the data, but you can find the pre prepared data in the data folder

 next run these commands to run the py files
 
 python check_environment.py

 python run_experiments.py

  python make_figures.py
  
  python viewer.py
 

  
