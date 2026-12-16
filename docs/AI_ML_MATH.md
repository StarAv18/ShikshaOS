# Mathematical reference

## Retrieval
For each term, multiply term frequency by 1 + ln(11 / (1 + document frequency)). Normalise the vector by its Euclidean norm. The query-document dot product then equals their cosine similarity. Matched keywords and curated phrase matches add bonuses. Sorting ten cards is deliberately simple. Scores are ranking values, never probabilities of being correct.

## Mastery
Let p be the current probability of mastery. For a correct observation, use weights 0.9p and 0.2(1−p). For a miss use 0.1p and 0.8(1−p). Divide the first weight by the sum to get posterior q. After the learning transition, p becomes 0.1 + 0.9q. The initial p is 0.5. No observation means no displayed estimate. The parameters are educational assumptions.

## Synthetic return modelling
For a past gap g and previous score s, the fitted linear predictor is z = intercept + w₁g + w₂s. The sigmoid 1/(1 + exp(−z)) estimates no return during the next seven days. Brier score averages (prediction − outcome)². Discrimination is measured with AUROC. Four groups compare observed and predicted rates on the held-out cohort. Return-by-day counts are cumulative, so they differ from exact-day retention.

## Formula checks
Projectile range v² sin(2θ)/g assumes a level landing. A small pendulum has T = 2π√(L/g). When L quadruples and g is unchanged, T doubles. A force F applied to a stationary object for t seconds gives displacement Ft²/(2m). Always confirm dimensions, assumptions and special values before comparing rounded displays.
