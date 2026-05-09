import pytest

from memory_manager.embeddings import cosine_similarity, mock_embed


def test_mock_embedding_is_deterministic():
    left = mock_embed("海外 AI security 早期项目")
    right = mock_embed("海外 AI security 早期项目")

    assert left == right
    assert len(left) == 16


def test_mock_embedding_similarity_prefers_related_text():
    query = mock_embed("海外早期项目")
    related = mock_embed("以后少推出海种子轮项目")
    unrelated = mock_embed("国内机器人团队")

    assert cosine_similarity(query, related) > cosine_similarity(query, unrelated)


def test_mock_embedding_rejects_invalid_dimensions():
    with pytest.raises(ValueError, match="dimensions must be positive"):
        mock_embed("海外项目", dimensions=0)


def test_cosine_similarity_rejects_dimension_mismatch():
    with pytest.raises(ValueError, match="same dimensions"):
        cosine_similarity([1.0], [1.0, 0.0])
