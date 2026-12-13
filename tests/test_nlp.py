import pytest
import torch

from src.model.baseline_tfidf import evaluate, train_baseline
from src.nlp.augment import augment
from src.nlp.dataset import (IntentDataset, create_dataloaders, encode_batch,
                             load_label_map, read_split)
from src.nlp.preprocess import tokenize
from src.nlp.vocab import PAD, UNK, Vocabulary

TEXTS = ["Quand est l'examen ?", "Où est le cours ?"]


@pytest.fixture
def vocab():
    return Vocabulary.build(TEXTS, max_len=4)


def test_vocab_encode(vocab):
    assert vocab.tokens[:2] == ["<pad>", "<unk>"]
    assert vocab.encode("zzz") == [UNK]
    assert vocab.encode("") == [UNK]
    assert len(vocab.encode("quand est l examen du cours")) == 4


def test_vocab_save_load(vocab, tmp_path):
    vocab.save(tmp_path / "v.json")
    loaded = Vocabulary.load(tmp_path / "v.json")
    assert (loaded.tokens, loaded.max_len) == (vocab.tokens, 4)


def test_padding(vocab):
    ids, lengths = encode_batch(["examen", "quand est l examen", ""], vocab)
    assert ids.shape == (3, 4) and ids.dtype == torch.long
    assert lengths.tolist() == [1, 4, 1]
    assert ids[0, 1:].tolist() == [PAD] * 3


def test_intention_inconnue(vocab):
    with pytest.raises(ValueError):
        IntentDataset(["x"], ["inconnue"], vocab, {"exam_date": 0})


def test_augmentation():
    texts, intents = augment(TEXTS + ["Merci"], ["exam_date", "course_list", "thanks"], n=2)
    assert texts[:3] == TEXTS + ["Merci"] and len(texts) == len(intents) > 3
    assert "merci svp" not in texts
    assert (texts, intents) == augment(TEXTS + ["Merci"], ["exam_date", "course_list", "thanks"], n=2)


def test_loaders_sans_fuite():
    loaders, vocab, label2id = create_dataloaders()
    train, val, test = (read_split(n) for n in ("train", "val", "test"))
    assert set(vocab.tokens[2:]) == {t for s in train["text"] for t in tokenize(s)}
    assert len(loaders["val"].dataset) == len(val)
    assert len(loaders["test"].dataset) == len(test)
    assert len(loaders["train"].dataset) > len(train)
    assert label2id == load_label_map() and len(label2id) == 28
    batch = next(iter(loaders["train"]))
    assert batch["input_ids"].shape[1] == batch["lengths"].max()


def test_baseline():
    model = train_baseline(TEXTS, ["exam_date", "course_list"])
    metrics, matrix = evaluate(model, TEXTS, ["exam_date", "course_list"],
                               ["exam_date", "course_list"])
    assert metrics["accuracy"] == 1 and matrix.values.sum() == 2
