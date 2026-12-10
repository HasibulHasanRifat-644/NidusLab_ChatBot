# Figure descriptions: write each one from the rendered page, then check it

Rules: only what is visible in the figure or its caption; every label, number and axis;
for trees/flows, every root-to-leaf path as an if/then rule. Mark 'Verified: yes' only after
you have compared it with the page image yourself.

## Figure 1.5.1 (PDF p.8, 1.5 The Machine Learning Workflow)

Caption: The iterative machine learning workflow. The test set is used only once, after all tuning is complete.

Image: debug/figure_pages/page_08.png

Description: Top row (left to right):

Define problem (light blue rounded box) → points right to Collect & clean data.

Collect & clean data (light blue rounded box) → points right to Engineer features.

Engineer features (light blue rounded box) → points right to Train model.

Train model (light blue rounded box) → points down to Evaluate on validation set.

Bottom row (right to left):
5. Evaluate on validation set (light blue rounded box) → points left to Tune hyperparameters.
6. Tune hyperparameters (light blue rounded box) → points left to Final test set check, and also has a curved solid blue feedback arrow pointing up-right back to Train model.
7. Final test set check (light blue rounded box) → points left to Deploy & monitor.
8. Deploy & monitor (light orange/peach rounded box with an orange border) → has a dashed orange feedback arrow labeled "new data" curving up-right back to Collect & clean data.

Verified: yes

## Figure 2.2.1 (PDF p.12, 2.2 Probability and Uncertainty)

Caption: Left: Gaussian curves with different means and spreads. Right: contours of a two-dimensional Gaussian with strongly correlated features.

Image: debug/figure_pages/page_12.png

Description: A two-panel figure comparing univariate and bivariate Gaussian distributions.

### Left Panel: Univariate Gaussian densities
* **Axes:** Horizontal axis labeled $x$ from `-6` to `6` (ticks every `2` units) and vertical axis with ticks from `0.0` to `0.5` (ticks every `0.1` units).
* **Curves (from legend):**
  * **Blue curve ($\mu = 0, \sigma = 1$):** Centered at $x = 0$, reaching a peak near `0.4`.
  * **Orange curve ($\mu = 0, \sigma = 2$):** Centered at $x = 0$, wider and flatter, reaching a peak near `0.2`.
  * **Green curve ($\mu = 2, \sigma = 0.7$):** Centered at $x = 2$, narrower and taller, peaking above `0.5`.

### Right Panel: Bivariate Gaussian, $\rho = 0.7$
* **Axes:** Horizontal axis labeled $x_1$ with ticks at `-2`, `0`, and `2`; vertical axis labeled $x_2$ with ticks from `-3` to `3` (ticks every `1` unit).
* **Plot:** A filled contour plot showing nested elliptical bands shaded in blue over a pale blue-tinted background, darkest near the center around $(0, 0)$ and elongated diagonally upward toward the upper right.

Verified: yes

## Figure 2.3.1 (PDF p.13, 2.3 Optimisation)

Caption: Gradient descent on a long, narrow valley. A modest learning rate (left) converges smoothly to the minimum (star); a large one (right) zig-zags across the valley.

Image: debug/figure_pages/page_13.png

Description: A two-panel figure showing optimization trajectories over elliptical contours for two different learning rates.

### Shared Elements in Both Panels
* **Axes:** Horizontal axis labeled $w_1$ and vertical axis labeled $w_2$, each ranging from `-3` to `3` with ticks every `1` unit.
* **Contours:** Concentric elliptical contour lines centered near $(0, 0)$, colored in shades of blue that are very light near the center and darker toward the outer edges.
* **Target / Minimum Marker:** A red star located at $(0, 0)$.
* **Trajectory:** An orange line connecting circular orange markers, starting in the upper-right quadrant (around $w_1 \approx 2.6, w_2 \approx 2.4$) and moving toward $(0, 0)$.

### Left Panel: Learning rate $\eta = 0.1$
* The orange path curves smoothly inward toward the red star at $(0, 0)$, with step markers becoming more closely spaced as it approaches the center.

### Right Panel: Learning rate $\eta = 0.6$
* The orange path zigzags sharply back and forth across the $w_2$-axis between positive and negative $w_1$ values while progressively moving closer to the red star at $(0, 0)$.


Verified: yes

## Figure 3.2.1 (PDF p.16, 3.2 Fitting by Least Squares)

Caption: A least-squares line fitted to 30 noisy observations. The dotted segments are residuals; the fitted line makes the sum of their squares as small as possible.

Image: debug/figure_pages/page_16.png

Description: A scatter plot showing a linear regression fit to a set of data points with vertical residual lines.

### Plot Elements
* **Axes:**
  * Horizontal axis labeled **Feature $x$** with ticks at `0`, `2`, `4`, `6`, `8`, and `10`.
  * Vertical axis labeled **Target $y$** with ticks at `5`, `10`, `15`, `20`, and `25`.
* **Legend (top left):**
  * **Observations:** Blue circular markers representing individual data points scattered around the trend line.
  * **Fit: $\hat{y} = 1.91x + 3.43$:** Solid orange straight line running diagonally from near $(0, 3.43)$ at the left to around $(10, 22.53)$ at the right.
* **Residuals:** Thin vertical dotted gray lines connecting each blue observation point to the corresponding point directly above or below it on the orange line.


Verified: yes

## Figure 3.3.1 (PDF p.17, 3.3 Flexibility, Underfitting and Overfitting)

Caption: Polynomial regression of increasing degree. The dashed curve is the true underlying pattern.

Image: debug/figure_pages/page_17.png

Description: A three-panel figure comparing polynomial curve fits of different degrees to a noisy data set and an underlying dashed curve.

### Shared Elements Across All Panels
* **Axes:** Horizontal axis labeled $x$ with ticks at `0.0`, `0.5`, and `1.0`; vertical axis labeled $y$ (shown on the left panel) with ticks at `-1`, `0`, and `1`.
* **Data Points:** Blue circular markers scattered near a smooth dashed gray wave-like curve that starts at `(0.0, 0.0)`, rises to a peak near `(0.25, 1.0)`, crosses `(0.5, 0.0)`, reaches a trough near `(0.75, -1.0)`, and ends near `(1.0, 0.0)`.
* **Fitted Curve:** A solid orange curve representing the polynomial fit for each panel's degree.

### Left Panel: Degree 1 (underfit)
* The orange curve is a straight line sloping downward from above `1.0` at $x = 0.0$ to just below `-1.0` at $x = 1.0$, capturing the overall downward trend but missing the curvature of the dashed curve and data points.

### Middle Panel: Degree 3 (good fit)
* The orange curve closely follows the dashed gray curve and passes near the blue points across most of the range from $x = 0.0$ to $x = 1.0$, curving downward near $x = 0.0$ and upward near $x = 1.0$.

### Right Panel: Degree 12 (overfit)
* The orange curve oscillates strongly and bends sharply through or near individual blue data points, extending well above the top and below the bottom of the plotted vertical range near the edges and between points.


Verified: yes

## Figure 3.4.1 (PDF p.18, 3.4 The Bias–Variance Trade-off)

Caption: As complexity grows, bias falls and variance rises. Error on new data is lowest in between.

Image: debug/figure_pages/page_18.png

Description: A line plot showing error components and expected test error as a function of model complexity.

### Axes and Reference Lines
* **Horizontal axis:** Labeled **Model complexity $\rightarrow$** (no numerical tick labels shown).
* **Vertical axis:** Labeled **Error** with ticks at `0.0`, `0.2`, `0.4`, `0.6`, `0.8`, `1.0`, `1.2`, and `1.4`.
* **Vertical dashed line:** Marks the position labeled **"sweet spot"** near the center of the plot, aligned with the minimum of the red curve.
* **Horizontal dotted line:** Represents **Irreducible noise**, positioned just below `0.1` on the vertical axis across the full width of the plot.

### Plotted Curves (from legend)
* **$\text{Bias}^2$ (blue curve):** Starts near `1.25` on the far left and decreases smoothly as model complexity increases, flattening near `0.05` on the far right.
* **Variance (orange curve):** Starts near `0.03` on the far left and increases smoothly as model complexity increases, rising above `1.1` on the far right.
* **Expected test error (red curve):** Starts near `1.36` on the far left, dips to a minimum just below `0.7` around the vertical dashed line, and rises to around `1.26` on the far right.
* **Irreducible noise (gray dotted line):** Shown in the legend and plotted horizontally across the lower region of the chart.


Verified: yes

## Figure 4.1.1 (PDF p.21, 4.1 Logistic Regression)

Caption: Left: the sigmoid function. Right: probability of class 1 predicted by logistic regression on two groups of points; the black line is the decision boundary at probability one half.

Image: debug/figure_pages/page_21.png

Description: A two-panel figure showing the sigmoid function on the left and a 2D logistic regression probability map on the right.

### Left Panel: Sigmoid $\sigma(z) = 1/(1 + e^{-z})$
* **Axes:** Horizontal axis labeled $z$ with ticks at `-5`, `0`, and `5`; vertical axis with ticks at `0.0`, `0.2`, `0.4`, `0.6`, `0.8`, and `1.0`.
* **Curve:** A smooth blue S-shaped curve rising from near `0.0` at negative $z$ toward `1.0` at positive $z$.
* **Reference Lines:** Dotted gray lines intersect at $(0, 0.5)$—a vertical dotted line at $z = 0$ and a horizontal dotted line at `0.5`.

### Right Panel: Logistic regression: $P(y = 1 \mid \mathbf{x})$
* **Axes:** Horizontal axis labeled $x_1$ and vertical axis labeled $x_2$, each ranging from `-4` to `4` with ticks every `2` units.
* **Probability Background & Colorbar:** Shaded contour bands transition diagonally from blue-gray in the lower-left region (near `0.00` on the right vertical colorbar) through white along a diagonal band to reddish-brown in the upper-right region (near `0.90` and above on the colorbar). The colorbar shows labeled tick marks at `0.00`, `0.15`, `0.30`, `0.45`, `0.60`, `0.75`, and `0.90`.
* **Decision Boundary & Data Points:** A solid black diagonal line runs across the probability transition band. Two clusters of circular points with white outlines are plotted: predominantly blue points in the lower-left region (with a couple of red points near the boundary) and predominantly red points in the upper-right region (with a couple of blue points near the boundary).


Verified: yes

## Figure 5.2.1 (PDF p.25, 5.2 Cross-Validation)

Caption: Five-fold cross-validation. Every example is used for validation exactly once.

Image: debug/figure_pages/page_25.png

Description: A diagram illustrating a 5-round cross-validation process across five equal segments (folds).

### Legend (Top)
* **Light blue/gray rectangle:** training fold
* **Orange rectangle:** validation fold

### Rounds (from top to bottom)
Each row consists of five adjacent rectangular blocks labeled on the left with a round number and on the right with a corresponding score:
* **Round 1:** 1st fold is orange (validation fold); 2nd–5th folds are light blue/gray (training fold) → labeled **score 1** on the right.
* **Round 2:** 2nd fold is orange (validation fold); 1st and 3rd–5th folds are light blue/gray (training fold) → labeled **score 2** on the right.
* **Round 3:** 3rd fold is orange (validation fold); 1st–2nd and 4th–5th folds are light blue/gray (training fold) → labeled **score 3** on the right.
* **Round 4:** 4th fold is orange (validation fold); 1st–3rd and 5th folds are light blue/gray (training fold) → labeled **score 4** on the right.
* **Round 5:** 5th fold is orange (validation fold); 1st–4th folds are light blue/gray (training fold) → labeled **score 5** on the right.

### Summary Text (Bottom)
* Centered text below the rows reads: **Cross-validation score = average of the five scores**

Verified: yes

## Figure 5.3.1 (PDF p.27, 5.3 Measuring Classification Performance)

Caption: ROC curves for two classifiers on the same test data.

Image: debug/figure_pages/page_27.png

Description: A Receiver Operating Characteristic (ROC) curve plot comparing two classifiers against a random guess baseline.

### Axes and Baseline
* **Horizontal axis:** Labeled **False positive rate** with ticks at `0.0`, `0.2`, `0.4`, `0.6`, `0.8`, and `1.0`.
* **Vertical axis:** Labeled **True positive rate** with ticks at `0.0`, `0.2`, `0.4`, `0.6`, `0.8`, and `1.0`.
* **Random guess (gray dashed diagonal line):** Extends linearly from `(0.0, 0.0)` in the bottom-left to `(1.0, 1.0)` in the top-right.

### Plotted Curves (from legend in bottom-right)
* **Logistic regression (AUC=0.86) (blue stepped curve):** Rises steeply from `(0.0, 0.0)` and levels off toward `(1.0, 1.0)`, staying above the dashed diagonal line across the plot while remaining below the orange curve.
* **k-NN (k=15) (AUC=0.95) (orange curve):** Rises even more steeply near a false positive rate of `0.0` to `0.2`, reaching above `0.9` before flattening toward `(1.0, 1.0)` above the blue curve.


Verified: yes

## Figure 5.5.1 (PDF p.27, 5.5 Diagnosing Problems)

Caption: Training and validation loss during training. The widening gap after the dashed line signals overfitting.

Image: debug/figure_pages/page_27.png

Description: A line plot comparing training loss and validation loss across training epochs, with a vertical marker indicating early stopping.

### Axes and Reference Marker
* **Horizontal axis:** Labeled **Epoch** with ticks at `0`, `20`, `40`, `60`, `80`, and `100`.
* **Vertical axis:** Labeled **Loss** with ticks at `0.0`, `0.2`, `0.4`, `0.6`, `0.8`, `1.0`, and `1.2`.
* **Early stop marker:** A vertical dashed gray line located around epoch `76`, with the text **"early stop"** printed to its right.

### Plotted Curves (from legend)
* **Training loss (blue curve):** Starts just below `1.2` near the beginning and decreases smoothly toward roughly `0.05` by epoch `100`.
* **Validation loss (orange curve):** Starts near `1.25` at the beginning, decreases smoothly above the blue curve to a minimum around `0.17` near epoch `76`, and ticks slightly upward toward about `0.18` by epoch `100`.

Verified: yes

## Figure 6.1.1 (PDF p.29, 6.1 k-Nearest Neighbours)

Caption: Decision regions of k-NN on two interleaved crescents. One neighbour overfits; seventy-five oversmooth.

Image: debug/figure_pages/page_29.png

Description: A three-panel figure showing 2D decision regions over the same set of blue and red data points for three values of $k$: $k = 1$, $k = 15$, and $k = 75$.

### Shared Elements Across All Panels
* **Axes:** Unlabeled horizontal and vertical axes with a black border along the left and bottom edges and no tick labels.
* **Data Points:** Scattered circular dots in two colors—blue dots mostly grouped in the upper-left/upper-middle area and dark red dots mostly grouped in the lower-right/lower-middle area, with some overlap near the middle boundary.
* **Decision Regions:** Shaded background regions in pale blue and pale reddish-pink separating the two classes.

### Left Panel: $k = 1$
* The boundary between the pale blue and pale reddish-pink regions is irregular and tightly wraps around individual points, including small isolated pockets/islands of reddish-pink inside the upper blue cluster and small blue indentations along the boundary.

### Middle Panel: $k = 15$
* The boundary is noticeably smoother than at $k = 1$, eliminating the small isolated pockets in the upper blue area while retaining moderate local waviness along the main border between the two clusters.

### Right Panel: $k = 75$
* The boundary forms a broad, much smoother transition across the plot with minimal small-scale jaggedness, dividing the upper-left pale blue region from the lower-right pale reddish-pink region.

Verified: yes

## Figure 7.1.1 (PDF p.33, 7.1 Decision Trees)

Caption: A two-level decision tree for loan approval. Every path from the root to a leaf is a readable rule.

Image: debug/figure_pages/page_33.png

Description: A tree diagram showing a decision process with three question nodes and four outcome boxes.

### Decision Nodes (Light Blue Rounded Boxes)
* **Root node (top):** **Income above 40k?**
  * Arrow labeled **"no"** points down-left to **Has guarantor?**.
  * Arrow labeled **"yes"** points down-right to **Debt ratio above 0.45?**.
* **Left child node:** **Has guarantor?**
  * Arrow labeled **"yes"** points down-left to **Approve**.
  * Arrow labeled **"no"** points down-right to **Reject**.
* **Right child node:** **Debt ratio above 0.45?**
  * Arrow labeled **"yes"** points down-left to **Reject**.
  * Arrow labeled **"no"** points down-right to **Approve**.

### Outcome Boxes (Light Peach/Cream Rectangular Boxes with Orange Borders)
* **Far left:** **Approve**
* **Center-left:** **Reject**
* **Center-right:** **Reject**
* **Far right:** **Approve**

Verified: yes

## Figure 7.1.2 (PDF p.34, 7.1 Decision Trees)

Caption: Three impurity measures for a two-class group, as the proportion of one class varies.

Image: debug/figure_pages/page_34.png

Description: A line plot comparing three impurity measures across proportions of class 1.

### Axes
* **Horizontal axis:** Labeled **Proportion of class 1, $p$** with ticks at `0.0`, `0.2`, `0.4`, `0.6`, `0.8`, and `1.0`.
* **Vertical axis:** Labeled **Impurity** with ticks at `0.0`, `0.2`, `0.4`, `0.6`, `0.8`, and `1.0`.

### Plotted Curves (from legend)
* **Entropy (bits) (blue curve):** Starts at `0.0` at $p = 0.0$, rises smoothly in a concave arch to a peak of `1.0` at $p = 0.5$, and returns smoothly to `0.0` at $p = 1.0$.
* **Gini $\times 2$ (orange curve):** Starts at `0.0` at $p = 0.0$, rises smoothly in a concave arch just below the blue curve to a peak of `1.0` at $p = 0.5$, and returns smoothly to `0.0` at $p = 1.0$.
* **Misclassification (green curve):** Starts at `0.0` at $p = 0.0$, rises linearly to a peak of `0.5` at $p = 0.5$, and decreases linearly back to `0.0` at $p = 1.0$.

Verified: yes

## Figure 7.3.1 (PDF p.36, 7.3 Support Vector Machines)

Caption: Left: a linear SVM with its margin (dashed) and support vectors (circled). Right: a kernel SVM drawing a curved boundary between two interleaved crescents.

Image: debug/figure_pages/page_36.png

Description: A two-panel figure illustrating support vector classification on two-dimensional data: a maximum-margin linear boundary on the left and a nonlinear RBF kernel boundary on the right.

### Left Panel: Maximum-margin hyperplane
* **Axes:** Horizontal axis labeled $x_1$ and vertical axis labeled $x_2$, each ranging from `-4` to `4` with ticks every `2` units.
* **Data Points:** Two clusters of circular markers—blue points in the lower-left region and dark red points in the upper-right region.
* **Hyperplane & Margins:** A solid black diagonal line separates the two classes equidistant between two parallel dashed gray margin lines. Three data points (one blue point near $(-1.0, -0.3)$ and two red points near $(0.3, 1.0)$ and $(1.0, 0.0)$) are circled with black rings along the dashed margin lines.

### Right Panel: RBF kernel boundary
* **Axes:** Horizontal axis labeled $x_1$ with ticks at `-1`, `0`, `1`, and `2`; vertical axis labeled $x_2$ with ticks at `-1.0`, `-0.5`, `0.0`, `0.5`, `1.0`, and `1.5`.
* **Data Points:** Two interlocking crescent-shaped clusters of circular markers—blue points forming an upper-left arc and dark red points forming a lower-right arc.
* **Decision Boundary & Regions:** A smooth curved solid black boundary winds between the two crescent clusters, dividing a pale blue shaded region on the left/upper-middle from a pale reddish-pink shaded region on the right/lower-middle.

Verified: yes

## Figure 8.1.1 (PDF p.39, 8.1 From Neurons to Networks)

Caption: A fully connected network with three inputs, two hidden layers of four units, and two outputs. Every arrow carries its own learned weight—46 parameters in all, including biases.

Image: debug/figure_pages/page_39.png

Description: A diagram illustrating a feed-forward neural network with four vertical columns of circular nodes arranged from left to right.

### Layer Labels (Top)
* **Input** (dark blue text above the first column)
* **Hidden 1** (dark blue text above the second column)
* **Hidden 2** (dark blue text above the third column)
* **Output** (orange text above the fourth column)

### Nodes and Connections
* **Input layer:** A vertical column of 3 light blue circular nodes with thin dark blue outlines.
* **Hidden 1 layer:** A vertical column of 4 light blue circular nodes with thin dark blue outlines. Every node in the Input layer has a thin gray arrow pointing to every node in Hidden 1 (12 directed connections).
* **Hidden 2 layer:** A vertical column of 4 light blue circular nodes with thin dark blue outlines. Every node in Hidden 1 has a thin gray arrow pointing to every node in Hidden 2 (16 directed connections).
* **Output layer:** A vertical column of 2 light peach/cream circular nodes with thin orange outlines. Every node in Hidden 2 has a thin gray arrow pointing to both nodes in the Output layer (8 directed connections).

Verified: yes

## Figure 8.2.1 (PDF p.39, 8.2 Activation Functions)

Caption: Common activation functions.

Image: debug/figure_pages/page_39.png

Description: A line plot comparing four activation functions across input values $z$.

### Axes and Reference Lines
* **Horizontal axis:** Labeled $z$ with ticks at `-4`, `-3`, `-2`, `-1`, `0`, `1`, `2`, `3`, and `4`.
* **Vertical axis:** Unlabeled with ticks at `-1`, `0`, `1`, `2`, and `3`.
* **Grid/Axis lines:** Thin gray lines intersect at $(0, 0)$—a vertical line at $z = 0$ and a horizontal line at `0`.

### Plotted Curves (from legend)
* **Sigmoid (blue solid curve):** Rises smoothly from near `0` at $z = -4$, passes through `0.5` at $z = 0$, and approaches `1` at $z = 4$.
* **tanh (orange solid curve):** Rises smoothly from near `-1` at $z = -4$, passes through `0` at $z = 0$, and approaches `1` at $z = 4$.
* **ReLU (green solid curve):** Stays flat at `0` for $z \le 0$ and rises linearly with a slope of `1` for $z > 0$ (passing through `(1, 1)`, `(2, 2)`, and `(3, 3)`).
* **Leaky ReLU (purple dashed curve):** Rises linearly with a small positive slope for $z < 0$ (from around `-0.4` at $z = -4$ to `0` at $z = 0$) and continues linearly with a slope of `1` for $z > 0$, overlapping the green ReLU line for positive $z$.

Verified: yes

## Figure 9.1.1 (PDF p.43, 9.1 Clustering)

Caption: k-means with three clusters. Crosses mark the centroids after 1, 2 and 10 rounds; starting from a poor position, they quickly migrate to the true groups.

Image: debug/figure_pages/page_43.png

Description: A three-panel figure showing the positions of three black "X" markers across three colored point clusters after 1, 2, and 10 iterations.

### Shared Elements Across All Panels
* **Axes:** Unlabeled horizontal and vertical axes with a dark border along the left and bottom edges and no tick labels.
* **Data Points:** Circular dots grouped into three distinct regions—light gray dots in the upper region, lime-green dots in the lower-left region, and teal dots in the lower-right region.
* **Markers:** Three bold black "X" markers positioned among the clusters.

### Left Panel: After 1 iteration
* One black "X" is located in the upper gray cluster slightly above its center, a second black "X" sits near the central region where the lime-green and teal dots meet, and a third black "X" is near the lower-right edge of the teal cluster.

### Middle Panel: After 2 iterations
* The upper black "X" is slightly lower toward the center of the gray cluster, the middle black "X" has shifted leftward into the lime-green cluster, and the lower-right black "X" has moved upward and left toward the middle of the teal cluster.

### Right Panel: After 10 iterations
* Each of the three black "X" markers rests near the central area of its respective cluster—one in the upper gray cluster, one in the lower-left lime-green cluster, and one in the lower-right teal cluster.

Verified: yes

## Figure 9.3.1 (PDF p.45, 9.3 Dimensionality Reduction)

Caption: Left: the two principal directions of correlated two-dimensional data. Right: explained variance for small images of handwritten digits; about 20 of the 64 components retain 90% of the variation.

Image: debug/figure_pages/page_45.png

Description: A two-panel figure showing principal directions on a 2D scatter plot on the left and a scree plot for 8×8 digit images on the right.

### Left Panel: Principal directions
* **Axes:** Horizontal axis labeled $x_1$ with ticks at `-4`, `-2`, `0`, `2`, `4`, and `6`; vertical axis labeled $x_2$ with ticks at `-2`, `0`, `2`, and `4`.
* **Data Points:** A cloud of blue circular markers elongated diagonally from lower-left to upper-right around `(0, 0)`.
* **Direction Vectors:** Two arrows originating near `(0, 0)`:
  * **PC1 (red arrow):** Points diagonally downward and to the left along the main elongation axis of the data cloud, with the label **"PC1"** in red near its arrowhead.
  * **PC2 (orange arrow):** Points shorter and diagonally downward and to the right, perpendicular to the main elongation axis, with the label **"PC2"** in orange near its arrowhead.

### Right Panel: Scree plot (8×8 digit images)
* **Axes:** Horizontal axis labeled **Component** with ticks at `0`, `10`, `20`, `30`, `40`, `50`, and `60` (extending past `60`); vertical axis labeled **Explained variance ratio** with ticks at `0.0`, `0.2`, `0.4`, `0.6`, `0.8`, and `1.0`.
* **Reference Line:** A horizontal dotted gray line at `0.9` across the plot.
* **Plotted Series (from legend in bottom-right):**
  * **Individual (blue bars):** Narrow vertical blue bars starting around `0.15` for the first component and decreasing step-by-step across early components toward near `0.0`.
  * **Cumulative (orange curve):** Rises steeply from near `0.15` at the first component, crosses the `0.9` dotted line around component `13`, and levels off smoothly toward `1.0` at higher component numbers.

Verified: yes
