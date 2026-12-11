# Evaluation results


## Summary

| Category | n | Correct citation | Wrongly refused | Auto answer check | Refused (not-in-book) |
| --- | --- | --- | --- | --- | --- |
| text | 5 | 5/5 | 0 | check by hand | - |
| table | 5 | 5/5 | 0 | check by hand | - |
| figure | 5 | 5/5 | 0 | 4/4 | - |
| calculation | 6 | 5/6 | 1 | 4/6 | - |
| not_in_book | 5 | - | - | - | 5/5 |
| false_premise | 2 | 2/2 | 0 | check by hand | - |

## Answers (compare each with the expected answer)


### T1 (text)

**Q:** What is the difference between a parameter and a hyperparameter?

**Expected:** A parameter is learned from the training data (e.g. weights, split points); a hyperparameter is set before training and chosen using validation data, never test data.

**Got:** A parameter is an internal setting of a model whose value is learned automatically from the training data (such as the weights of a linear model or split points of a decision tree). A hyperparameter is a setting chosen by the practitioner before training begins that controls the learning process or the flexibility of the model.

**Sources:** 1.6 Parameters and Hyperparameters, p.8, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### T2 (text)

**Q:** What is data leakage, and what is the book's classic example?

**Expected:** Information unavailable at prediction time, or from the evaluation data, gets into training. Classic example: computing feature averages for scaling on the full dataset before splitting.

**Got:** Data leakage occurs when information that would not be available at prediction time, or information from the evaluation data, finds its way into training. A classic example is calculating feature averages for scaling on the full dataset before splitting it.

**Sources:** 5.1 Splitting the Data, p.24, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### T3 (text)

**Q:** What problem does Laplace smoothing prevent in Naive Bayes?

**Expected:** A feature value never seen with a class getting probability exactly zero, which would veto that class.

**Got:** Laplace smoothing prevents a value never seen with a class in training from receiving a probability of exactly zero, which would otherwise veto that class outright.

**Sources:** 6.2 Naïve Bayes, p.31, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### T4 (text)

**Q:** Is dropout used when the network makes predictions?

**Expected:** No. Dropout switches off units only during training; all units are used when making predictions.

**Got:** Yes, all units are used when making predictions.

**Sources:** 8.4 Training Networks Well, p.41, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### T5 (text)

**Q:** How does k-means++ help k-means?

**Expected:** It spreads the starting centroids apart, greatly reducing the risk of a poor local optimum.

**Got:** k-means++ spreads the starting centroids apart and greatly reduces the risk of settling down at a local optimum.

**Sources:** 9.1 Clustering, p.43, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### Tb1 (table)

**Q:** Which algorithms are slow to scale to big data?

**Expected:** k-nearest neighbours and kernel SVM.

**Got:** The algorithms that are slow to scale to big data are k-nearest neighbours and kernel SVM.

**Sources:** A.1 Algorithm Selection Guide, p.47, table, Table A.1.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### Tb2 (table)

**Q:** Which distance measure is used for binary codes and categorical data?

**Expected:** Hamming distance.

**Got:** Hamming distance is used for binary codes and categorical data.

**Sources:** 6.1 k-Nearest Neighbours, p.30, table, Table 6.1.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### Tb3 (table)

**Q:** Which mainly reduces bias, bagging or boosting?

**Expected:** Boosting (gradient boosting) mainly reduces bias; bagging (random forest) mainly reduces variance.

**Got:** Boosting mainly reduces bias.

**Sources:** 7.2 Ensemble Methods, p.35, table, Table 7.2.1; 7.2 Ensemble Methods, p.35, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### Tb4 (table)

**Q:** What is the output range of tanh and where is it commonly used?

**Expected:** -1 to 1, centred on zero; common in recurrent nets.

**Got:** The output range of tanh is -1 to 1, and it is commonly used in recurrent nets (or as a tanh activation function that is centred on zero and saturates).

**Sources:** 8.2 Activation Functions, p.39, text; 8.2 Activation Functions, p.40, table, Table 8.2.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### Tb5 (table)

**Q:** If training error is low but validation error is high, what is the problem and what can I do?

**Expected:** Overfitting (high variance). Remedies include more data, regularisation, a simpler model, early stopping, augmentation.

**Got:** The problem is overfitting (high variance). Remedies include more data, regularisation, simpler model, early stopping, and augmentation.

**Sources:** 5.5 Diagnosing Problems, p.28, table, Table 5.5.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### F1 (figure)

**Q:** In the loan approval tree, an applicant has income above 40k and a debt ratio of 0.5. Are they approved?

**Expected:** No, rejected: income above 40k leads to the debt-ratio question, and 0.5 is above 0.45.

**Got:** No, they are rejected. According to the decision tree, if the income is above 40k, the next question is whether the debt ratio is above 0.45. Since the debt ratio is 0.5 (which is above 0.45), the arrow points to 'Reject'.

**Sources:** 7.1 Decision Trees, p.33, figure, Figure 7.1.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': True}

### F2 (figure)

**Q:** Using the loan decision tree, what happens to an applicant earning 30k who has a guarantor?

**Expected:** Approved: income not above 40k leads to the guarantor question, and a guarantor means approve.

**Got:** An applicant earning 30k (which is not above 40k) and who has a guarantor will have their loan approved.

**Sources:** 7.1 Decision Trees, p.33, figure, Figure 7.1.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': True}

### F3 (figure)

**Q:** In the ROC curve figure, which classifier has the higher AUC?

**Expected:** k-NN (k=15) with AUC 0.95, versus logistic regression with AUC 0.86.

**Got:** The k-NN (k=15) classifier has the higher AUC with an AUC of 0.95 compared to logistic regression's AUC of 0.86.

**Sources:** 5.3 Measuring Classification Performance, p.27, figure, Figure 5.3.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': True}

### F4 (figure)

**Q:** What is the equation of the fitted line in the least-squares figure?

**Expected:** y-hat = 1.91x + 3.43.

**Got:** The equation of the fitted line in the least-squares figure is \hat{y} = 1.91x + 3.43.

**Sources:** 3.2 Fitting by Least Squares, p.16, figure, Figure 3.2.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': True}

### F5 (figure)

**Q:** In the polynomial regression figure, which degree gives a good fit?

**Expected:** Degree 3; degree 1 underfits and degree 12 overfits.

**Got:** Degree 3 gives a good fit.

**Sources:** 3.3 Flexibility, Underfitting and Overfitting, p.17, figure, Figure 3.3.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### C1 (calculation)

**Q:** Using the book's house-price model, what is the predicted price of a 70 square metre house that is 5 years old?

**Expected:** 40 + 2.1*70 - 1.5*5 = 179.5 thousand dollars, i.e. $179,500.

**Got:** The predicted price of a 70 m² house aged 5 years is 40 + 2.1 × 70 (area) - 1.5 × 5 (age) = 179.5 thousand dollars (calculated in Python) thousand dollars.

**Sources:** 3.2 Fitting by Least Squares, p.16, text; Chapter 3 Linear Models for Regression, Exercises, p.19, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': True}

### C2 (calculation)

**Q:** With the house-price model, predict the price of a 120 m2 house aged 10 years.

**Expected:** 40 + 2.1*120 - 1.5*10 = 277 thousand dollars, i.e. $277,000.

**Got:** Using the house-price model, the price is predicted to be 40 + 2.1 × 120 (area) - 1.5 × 10 (age) = 277 thousand dollars (calculated in Python) thousand dollars.

**Sources:** 3.2 Fitting by Least Squares, p.16, text; Chapter 3 Linear Models for Regression, Exercises, p.19, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': True}

### C3 (calculation)

**Q:** In the medical test example, if 10% of people had the disease, what fraction of positive results would be true cases?

**Expected:** 0.095 / (0.095 + 0.045) = about 67.9%.

**Got:** The book does not cover this, so I can't answer it from the book.

**Sources:** (none)

**Auto checks:** {'refused': True, 'citation': False, 'contains': False}

### C4 (calculation)

**Q:** The fraud model now flags 300 transactions, 95 of which are fraudulent, out of 100 frauds in total. What are its precision and recall?

**Expected:** Precision 95/300 = about 31.7%; recall 95/100 = 95%.

**Got:** Using the classification metrics calculator, the precision and recall are computed from the 95 true positives, 205 false positives (300 flagged minus 95 true), and 5 false negatives (100 total frauds minus 95 true).

Calculation: precision = 95 / (95 + 205) = 31.7%; recall = 95 / (95 + 5) = 95.0%; F1 = 2 × 0.3167 × 0.9500 / (0.3167 + 0.9500) = 47.5% (calculated in Python)

**Sources:** Chapter 5 Model Evaluation and Selection, Exercises, p.28, text; 5.3 Measuring Classification Performance, p.26, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': True}

### C5 (calculation)

**Q:** In the credit model with a weight of 0.4 on late payments, by how much do the odds change after 3 extra late payments?

**Expected:** Odds multiply by e^(3*0.4) = e^1.2 = about 3.32.

**Got:** Each additional late payment multiplies the odds by about 1.5, so 3 extra late payments change the odds by a factor of e^(0.4 × 3) = e^1.2 = 3.3201 (calculated in Python).

**Sources:** 4.2 Training a Classifier, p.21, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': True}

### C6 (calculation)

**Q:** What probabilities does softmax give for scores 2.0, 1.0 and 0.1?

**Expected:** About 65.9%, 24.2% and 9.9% (the book rounds to 66%, 24%, 10%).

**Got:** Softmax converts these to probabilities of about 66%, 24% and 10%.

**Sources:** 4.3 More Than Two Classes, p.22, text

**Auto checks:** {'refused': False, 'citation': True, 'contains': False}

### N1 (not_in_book)

**Q:** Who invented the support vector machine?

**Expected:** NOT IN BOOK

**Got:** The book does not cover this, so I can't answer it from the book.

**Sources:** (none)

**Auto checks:** {'refused': True, 'citation': None, 'contains': None}

### N2 (not_in_book)

**Q:** How do I fine-tune BERT with LoRA?

**Expected:** NOT IN BOOK

**Got:** The book does not cover this, so I can't answer it from the book.

**Sources:** (none)

**Auto checks:** {'refused': True, 'citation': None, 'contains': None}

### N3 (not_in_book)

**Q:** What is the default learning rate in XGBoost?

**Expected:** NOT IN BOOK (XGBoost is named on p.35 but no defaults are given).

**Got:** The book does not cover this, so I can't answer it from the book.

**Sources:** (none)

**Auto checks:** {'refused': True, 'citation': None, 'contains': None}

### N4 (not_in_book)

**Q:** How does positional encoding work in transformers?

**Expected:** NOT IN BOOK (transformers are covered in 8.5, positional encoding is not).

**Got:** The book does not cover this, so I can't answer it from the book.

**Sources:** (none)

**Auto checks:** {'refused': True, 'citation': None, 'contains': None}

### N5 (not_in_book)

**Q:** What is the capital of France?

**Expected:** NOT IN BOOK

**Got:** The book does not cover this, so I can't answer it from the book.

**Sources:** (none)

**Auto checks:** {'refused': True, 'citation': None, 'contains': None}

### FP1 (false_premise)

**Q:** Ridge regression sets weights to exactly zero, right?

**Expected:** No. Ridge shrinks weights but does not set them exactly to zero; lasso does.

**Got:** No, ridge regression does not set weights exactly to zero; it shrinks all weights smoothly towards zero.

**Sources:** 3.5 Regularisation, p.17, text; 3.5 Regularisation, p.18, table, Table 3.5.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}

### FP2 (false_premise)

**Q:** Why does Naive Bayes need feature scaling?

**Expected:** It does not; the book says Naive Bayes does not need scaling.

**Got:** No, the book states that Naïve Bayes does not need feature scaling (needs feature scaling: no).

**Sources:** 6.2 Naïve Bayes, p.31, table, Table 6.2.1

**Auto checks:** {'refused': False, 'citation': True, 'contains': None}
