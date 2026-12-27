# District yield prediction

Run python scripts/yield_features.py with pandas and numpy. Use the corresponding column list for each dataset. Train separately by crop and horizon. Target is yield_kg_ha. District, year, cutoff and split identify records.

Day 1 is the assumed season start from seasonal integration, June 1 for soybean and October 1 for wheat. The first 90 days are divided into three equal blocks. The later wheat snapshot adds days 91ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œ150. All rolling windows and consecutive runs are confined to the snapshot. A dry day has under 1 mm of rainfall. A hot day has a maximum of at least 35 C. Heat excess sums degrees above 35 C. A dry spell counts one continuous run of at least seven dry days.

Prior yield statistics use exact crop years t-2, t-3 and t-4 in the same district and crop. The count is the number available. Standard deviation requires two observations. Missing values must be imputed using training data only. The lag is a conservative assumption pending verification of publication dates. NASA POWER historical data may have revisions or reporting delays. Operational validation requires dated releases.

Train on years through 2010, validate on 2011 and reserve 2012ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œ2013 for testing. Use rolling year folds within training for tuning. Fit preprocessing separately in every fold. Compare both wheat horizons on identical keys. Keep all target-derived columns outside the predictors. Avoid using the test period to choose a model.
