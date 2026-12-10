# Numbered equations, written out by hand from the book (the PDF text flattens fractions)

Check each one against its PDF page before committing.

## Equation 2.2.1 (PDF p.11, 2.2 Probability and Uncertainty)

Bayes' theorem:
P(hypothesis | evidence) = P(evidence | hypothesis) × P(hypothesis) / P(evidence)

The posterior (probability of the hypothesis after seeing the evidence) is proportional to the likelihood (probability of the evidence under the hypothesis) multiplied by the prior (probability of the hypothesis before seeing the evidence).

## Equation 2.3.1 (PDF p.13, 2.3 Optimisation)

Gradient descent update:
new weights = old weights − learning rate × gradient

Gradient descent minimises an objective by repeatedly taking a small step in the direction opposite to the gradient.

## Equation 3.1.1 (PDF p.15, 3.1 The Linear Model)

Linear model with a single feature:
predicted value = intercept + weight × feature

With several features the line becomes a flat plane or hyperplane, but the interpretation of each weight is the same.

## Equation 4.1.1 (PDF p.20, 4.1 Logistic Regression)

Sigmoid (logistic) function:
sigmoid(z) = 1 / (1 + e^(−z))

It maps any real number to a value strictly between 0 and 1; a score of zero maps to exactly one half.
