import pytest
from unittest.mock import Mock, patch
from src.scheduler.leader_election import LeaderElection

@pytest.fixture
def mock_redis():
    """Mock Redis client"""
    with patch('src.common.redis_client.RedisClient') as mock:
        redis_client = Mock()
        mock.return_value.get_client.return_value = redis_client
        yield redis_client

def test_acquire_leadership_success(mock_redis):
    """Test successful leadership acquisition"""
    mock_redis.set.return_value = True
    
    leader_election = LeaderElection()
    result = leader_election.acquire_leadership()
    
    assert result == True
    assert leader_election.is_leader == True

def test_acquire_leadership_failure(mock_redis):
    """Test failed leadership acquisition"""
    mock_redis.set.return_value = False
    
    leader_election = LeaderElection()
    result = leader_election.acquire_leadership()
    
    assert result == False
    assert leader_election.is_leader == False

def test_renew_leadership(mock_redis):
    """Test leadership renewal"""
    leader_election = LeaderElection()
    leader_election.is_leader = True
    
    mock_redis.get.return_value = leader_election.instance_id
    
    result = leader_election.renew_leadership()
    
    assert result == True
    assert mock_redis.expire.called

def test_release_leadership(mock_redis):
    """Test leadership release"""
    leader_election = LeaderElection()
    leader_election.is_leader = True
    
    mock_redis.get.return_value = leader_election.instance_id
    
    leader_election.release_leadership()
    
    assert mock_redis.delete.called
    assert leader_election.is_leader == False
