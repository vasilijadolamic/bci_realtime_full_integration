# Welcome to groups 1's realtime Non-Invasive BCI repository


## Pipeline

### Offline LDA training
The experiment is performed and markers are sent using the [file](markerhelper.py).

In [file](Offline_train_test.py), we load [file](training_lda.xdf) and epoch it around the markers using the closest corresponding timestamp. Half of the epochs are then dropped since they do not correspond to the 4s motor-imagery part of the trial. 

The epochs are then stored into [file](Epoched_data_test.csv) from which features are extracted using the same pipeline that will be described below. The [file](features_labeled.csv) file contains the mean logged mu power for electrodes C3 and C4 respectively. This data is then used to train and test the LDA offline using 5-fold cross-validation. 

### Streaming
[file](simulate_stream.py) can be used to simulate random EEG data. 

[file](simulate_stream_from_file.py) streams data in an online manner from [file](Epoched_data_stream.csv) which is created using the same pipeline described above with the [file](stream_xdf_test.xdf) using the [file](streaming xdf.py) script.

### System loop
[file](run_bci.py) trains the LDA using [file](features_labeled.csv), and initializes the RealTimeBCI class and calls the run function in [file](system.py) which runs the following components in order.

In order to run the BCI-loop, please run any file mentioned in the streaming section and then run [file](run_bci.py).

#### Acquisition
[file](acquisition.py) pulls samples and timestamps from the inlet before returning the sample. We considered using pull_chunk for latency improvement. However, this resulted in empty lists being pulled. The code we would've used is commented out in this file.

#### Quasi-Causal Bandpass Filter
In, [file](preprocessing.py) we apply a Quasi-Causal Bandpass 8-30Hz filter to isolate the mu and beta bands with a delay size of 30 samples to avoid non-linear phase shift observable in Infinit-Impulse Response filters. The function takes in a sample and returns the corresponding filtered sample.

#### Feature extraction
[file](features.py) contains the SlidingWindow function which creates a buffer of 250 samples over which the samples are computed.
A new windowing is computed every 62 samples, resulting in a 75.2% overlap between windows. The compute function is then called by [file](system.py) and computes the features by extracting the power spectral density using Welch's method. The mu band power is extracted and averaged. The final returned features are the mu logged power of C3 and C4 electrodes.

#### Classifier
[file](classifier.py) is used to train the LDA offline and make the prediction online.

#### Feedback
[file](feedback.py) the VisualBar class where we update and and draw the visual feedback. From the classifier we take the predict_proba which gives us the predictions for the classifier predicting left or right. Based on those predictions we update the visual bar to move left or right the higher the probability the more the bar will move, if the probability of right is 1 it will fully move to the right and the other way around. (Because we initialise the value possition to be 0.5 - we initialise the bar in the middle, and because our predictions are never too high our bar ossilates in the middle). Moreover we use the EMA strategy to smooth the changes in the bar, we use an alpha paramiter that stabalizes and smooths, the lower it gets. We choose 0.5, which makes the change highly responsive, in our case it is ok because the diffrence between the probabilities is never too big, it also has lower latency compared to a smaller alpha however it also retains significant raw BCI jitters. We also did not notice a visibal diffrence between the two paramiter (0.05 and 0.5).

## Logging
In the [file](system.py) we log the latencies of different components of the system. We time them using the [file](profiler.py) and write them to a csv file. We log the latency for pulling the EEG, filtering, windowing, feature extraction, visualising, classifying and giving the user feedback. For the pulling and filtering, we calculate the latency per sample and for the total latency once the feature extraction is performed. 

[file](system.py) implements write_csv and write_prod. The first function creates and wries two logger files that log the latencies in the pipeline, both show the action that couses the latency, the latency amount in ms and the timetamp. 

The first logger [file](latency_sample_log.csv) logs the latencies for each sample. The first calculated latencies for sample pulling, filtering and windowing, are higher than the following ones as they take into account, the LSL connection establishment, the initial filtering delay and the initial windowing buffer delay, respectively.

The second logger file [file](latency_trial_log.csv) logs the latencies per each trial/feature.

The third logger [file](probabilities_log.csv) logs the predictions and probabilities (of both classes - left and right) from the classifier for each trial.

## Visulisation
[file](visualise_eeg.py) is used to plot the 8 channels of a realtime EEG stream (streaming from .xdf file). Initialised with 8 flat lines till the buffer is filled with enough samples, then the data is plotted onto the graph. As this causes a lot of latency, it is possible to turn the visualisation off in the [file](config.yaml) file.

[file](visualise_feature.py)
Interactive plot for the stability of the features. The log mu band power over C3 and C4 are plotted and updated for each feature vector. As this plot also causes a lot of latency, it is possible to turn the visualisation off in the [file](config.yaml) file.

## Configuration 
[file](config.yaml) is the file we use to configure our variables.
For the Bandpass filter we use a delay size of 30 samples to minimize latency while avoiding edge-filtering distortion. Since the delay of the samples is dependent on the filter order we chose a low filter order of 4.

Regarding the windowing, we kept the default 250 size with 62 steps as opting for a bigger window was not worth it considering our data and a smaller window was not necessary given our latencies/initial delay. The smoothing value was set to 0.5 as the transition were
not too harsh given the probabilities we had. Lastly, if you want to enable feature and/or eeg stream visualisation, please set the corresponding section to "yes".








