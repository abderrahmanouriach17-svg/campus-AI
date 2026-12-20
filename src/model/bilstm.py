"""Architecture : Embedding -> BiLSTM -> pooling (max + moyenne) tenant compte des longueurs -> Linear."""
import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence

from src.nlp.vocab import PAD


class BiLSTMClassifier(nn.Module):
    def __init__(self, vocab_size, num_classes, embed_dim=100, hidden_dim=128,
                 num_layers=1, dropout=0.3):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=PAD)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, num_layers=num_layers,
                            batch_first=True, bidirectional=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.dropout = nn.Dropout(dropout)
        # max pooling + mean pooling, chacun de taille 2 * hidden_dim (bidirectionnel)
        self.classifier = nn.Linear(4 * hidden_dim, num_classes)

    def forward(self, input_ids, lengths):
        """input_ids [B, L] (PAD=0), lengths [B] (>= 1) -> logits [B, num_classes]."""
        x = self.dropout(self.embedding(input_ids))
        packed = pack_padded_sequence(x, lengths.cpu(), batch_first=True, enforce_sorted=False)
        output, _ = self.lstm(packed)
        output, _ = pad_packed_sequence(output, batch_first=True, total_length=input_ids.size(1))

        # Masque : le padding ne doit jamais compter dans le pooling.
        lengths = lengths.to(output.device)
        mask = (torch.arange(output.size(1), device=output.device)[None, :]
                < lengths[:, None]).unsqueeze(-1)
        max_pool = output.masked_fill(~mask, -1e9).max(dim=1).values
        mean_pool = (output * mask).sum(dim=1) / lengths.unsqueeze(1).float()
        features = self.dropout(torch.cat([max_pool, mean_pool], dim=1))
        return self.classifier(features)
