import torch
from torch import nn


class FTTransformer(nn.Module):
    def __init__(
        self,
        n_num,
        category_cardinalities,
        d_model=128,
        n_heads=8,
        n_layers=4,
        dropout=0.20
    ):
        super().__init__()

        self.n_num = n_num
        self.n_cat = len(category_cardinalities)
        self.d_model = d_model

        if n_num + self.n_cat == 0:
            raise ValueError("No usable input features.")

        self.num_weight = nn.Parameter(
            torch.randn(n_num, d_model) * 0.02
        )
        self.num_bias = nn.Parameter(
            torch.zeros(n_num, d_model)
        )

        self.cat_embeddings = nn.ModuleList([
            nn.Embedding(cardinality, d_model)
            for cardinality in category_cardinalities
        ])

        self.feature_embeddings = nn.Parameter(
            torch.randn(n_num + self.n_cat, d_model) * 0.02
        )

        self.cls_token = nn.Parameter(
            torch.randn(1, 1, d_model) * 0.02
        )

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=n_heads,
            dim_feedforward=d_model * 4,
            dropout=dropout,
            activation="gelu",
            batch_first=True,
            norm_first=True
        )

        self.transformer = nn.TransformerEncoder(
            encoder_layer,
            num_layers=n_layers
        )

        self.norm = nn.LayerNorm(d_model)

        self.classifier = nn.Sequential(
            nn.Linear(d_model, 64),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(64, 1)
        )

    def forward(self, numerical, categorical):

        batch_size = numerical.shape[0]
        tokens = []

        if self.n_num > 0:
            numerical_tokens = (
                numerical.unsqueeze(-1) * self.num_weight.unsqueeze(0)
                + self.num_bias.unsqueeze(0)
            )

            numerical_tokens = (
                numerical_tokens
                + self.feature_embeddings[:self.n_num].unsqueeze(0)
            )

            tokens.append(numerical_tokens)

        if self.n_cat > 0:
            categorical_tokens = []

            for index, embedding in enumerate(self.cat_embeddings):
                token = embedding(categorical[:, index])

                token = token + self.feature_embeddings[
                    self.n_num + index
                ]

                categorical_tokens.append(token)

            categorical_tokens = torch.stack(
                categorical_tokens,
                dim=1
            )

            tokens.append(categorical_tokens)

        feature_tokens = torch.cat(tokens, dim=1)

        cls = self.cls_token.expand(batch_size, -1, -1)

        sequence = torch.cat(
            [cls, feature_tokens],
            dim=1
        )

        encoded = self.transformer(sequence)

        representation = self.norm(encoded[:, 0])

        return self.classifier(representation).squeeze(-1)
