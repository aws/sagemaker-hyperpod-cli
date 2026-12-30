import unittest
from unittest.mock import patch, MagicMock, Mock
import pytest
from kubernetes.client.exceptions import ApiException

from sagemaker.hyperpod.training import (
    HyperPodPytorchJob,
    HyperPodPytorchJobStatus,
    Containers,
    ReplicaSpec,
    Resources,
    RunPolicy,
    Spec,
    Template,
    _load_hp_job,
    _load_hp_job_list,
)
from sagemaker.hyperpod.training.hyperpod_pytorch_job import list_accelerator_partition_types
from sagemaker.hyperpod.common.config import Metadata


class TestHyperPodPytorchJob(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures"""
        self.metadata = Metadata(name="test-job", namespace="default")
        replica_specs = [
            ReplicaSpec(
                name="pod",
                template=Template(
                    spec=Spec(
                        containers=[
                            Containers(
                                name="test-container",
                                image="test-image",
                                resources=Resources(
                                    requests={"nvidia.com/gpu": "0"},
                                    limits={"nvidia.com/gpu": "0"},
                                ),
                            )
                        ]
                    )
                ),
            )
        ]
        run_policy = RunPolicy(clean_pod_policy="None")
        self.job = HyperPodPytorchJob(
            metadata=self.metadata,
            nproc_per_node="auto",
            replica_specs=replica_specs,
            run_policy=run_policy,
        )
        
    @patch("kubernetes.config.load_kube_config")
    def test_verify_kube_config(self, mock_load_config):
        """Test verify_kube_config method"""        
        HyperPodPytorchJob.is_kubeconfig_loaded = False
        
        # Mock the verify_kubernetes_version_compatibility function directly in the module
        with patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.verify_kubernetes_version_compatibility") as mock_verify:
            HyperPodPytorchJob.verify_kube_config()
            
            mock_load_config.assert_called_once()
            mock_verify.assert_called_once()
            self.assertTrue(HyperPodPytorchJob.is_kubeconfig_loaded)
            
            mock_load_config.reset_mock()
            mock_verify.reset_mock()
            
            # Second call should do nothing since config is already loaded
            HyperPodPytorchJob.verify_kube_config()
            
            mock_load_config.assert_not_called()
            mock_verify.assert_not_called()

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CustomObjectsApi")
    def test_create_success(self, mock_custom_api, mock_verify_config):
        """Test successful job creation"""
        mock_api_instance = MagicMock()
        mock_custom_api.return_value = mock_api_instance

        self.job.create(debug=True)

        mock_verify_config.assert_called_once()
        mock_custom_api.assert_called_once()
        mock_api_instance.create_namespaced_custom_object.assert_called_once()

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CustomObjectsApi")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.handle_exception")
    def test_create_api_exception(
        self, mock_handle_exception, mock_custom_api, mock_verify_config
    ):
        """Test job creation with API exception"""
        mock_api_instance = MagicMock()
        mock_custom_api.return_value = mock_api_instance
        mock_api_instance.create_namespaced_custom_object.side_effect = ApiException(
            status=409
        )

        self.job.create()

        mock_handle_exception.assert_called_once()

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CustomObjectsApi")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job._load_hp_job_list")
    def test_list_success(self, mock_load_list, mock_custom_api, mock_verify_config):
        """Test successful job listing"""
        mock_api_instance = MagicMock()
        mock_custom_api.return_value = mock_api_instance
        mock_response = {"items": [{"metadata": {"name": "test-job"}}]}
        mock_api_instance.list_namespaced_custom_object.return_value = mock_response
        mock_load_list.return_value = [
            HyperPodPytorchJob(metadata=Metadata(name="test-job"))
        ]

        result = HyperPodPytorchJob.list("test-namespace")

        mock_verify_config.assert_called_once()
        mock_api_instance.list_namespaced_custom_object.assert_called_once_with(
            group="sagemaker.amazonaws.com",
            version="v1",
            namespace="test-namespace",
            plural="hyperpodpytorchjobs",
        )
        mock_load_list.assert_called_once_with(mock_response)
        self.assertEqual(
            result, [HyperPodPytorchJob(metadata=Metadata(name="test-job"))]
        )

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CustomObjectsApi")
    def test_delete_success(self, mock_custom_api, mock_verify_config):
        """Test successful job deletion"""
        mock_api_instance = MagicMock()
        mock_custom_api.return_value = mock_api_instance

        self.job.delete()

        mock_api_instance.delete_namespaced_custom_object.assert_called_once_with(
            group="sagemaker.amazonaws.com",
            version="v1",
            namespace="default",
            plural="hyperpodpytorchjobs",
            name="test-job",
        )

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CustomObjectsApi")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job._load_hp_job")
    def test_get_success(self, mock_load_job, mock_custom_api, mock_verify_config):
        """Test successful job retrieval"""
        mock_api_instance = MagicMock()
        mock_custom_api.return_value = mock_api_instance
        mock_response = {"metadata": {"name": "test-job"}}
        mock_api_instance.get_namespaced_custom_object.return_value = mock_response
        replica_specs = [
            ReplicaSpec(
                name="pod",
                template=Template(
                    spec=Spec(
                        containers=[
                            Containers(
                                name="test-container",
                                image="test-image",
                                resources=Resources(
                                    requests={"nvidia.com/gpu": "0"},
                                    limits={"nvidia.com/gpu": "0"},
                                ),
                            )
                        ]
                    )
                ),
            )
        ]
        run_policy = RunPolicy(clean_pod_policy="None")
        expected_job = HyperPodPytorchJob(
            metadata=self.metadata,
            nproc_per_node="auto",
            replica_specs=replica_specs,
            run_policy=run_policy,
        )
        mock_load_job.return_value = expected_job

        result = HyperPodPytorchJob.get("test-job", "test-namespace")

        mock_api_instance.get_namespaced_custom_object.assert_called_once_with(
            group="sagemaker.amazonaws.com",
            version="v1",
            namespace="test-namespace",
            plural="hyperpodpytorchjobs",
            name="test-job",
            _request_timeout=10,
        )
        mock_load_job.assert_called_once_with(mock_response)
        self.assertEqual(result, expected_job)

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CustomObjectsApi")
    def test_refresh_success(self, mock_custom_api, mock_verify_config):
        """Test successful job refresh"""
        mock_api_instance = MagicMock()
        mock_custom_api.return_value = mock_api_instance
        mock_response = {
            "status": {"completionTime": "2023-01-01T00:00:00Z", "conditions": []}
        }
        mock_api_instance.get_namespaced_custom_object.return_value = mock_response

        self.job.refresh()

        mock_api_instance.get_namespaced_custom_object.assert_called_once_with(
            group="sagemaker.amazonaws.com",
            version="v1",
            namespace="default",
            plural="hyperpodpytorchjobs",
            name="test-job",
        )
        self.assertIsInstance(self.job.status, HyperPodPytorchJobStatus)

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.config.load_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CoreV1Api")
    def test_list_pods_success(self, mock_core_api, mock_load_config, mock_verify_config):
        """Test successful pod listing"""
        mock_api_instance = MagicMock()
        mock_core_api.return_value = mock_api_instance

        # Mock pod response — label selector handles filtering, so all returned items belong to this job
        mock_pod1 = MagicMock()
        mock_pod1.metadata.name = "test-job-pod-0"
        mock_pod2 = MagicMock()
        mock_pod2.metadata.name = "test-job-pod-1"

        mock_response = MagicMock()
        mock_response.items = [mock_pod1, mock_pod2]
        mock_api_instance.list_namespaced_pod.return_value = mock_response

        result = self.job.list_pods()

        mock_load_config.assert_called_once()
        mock_api_instance.list_namespaced_pod.assert_called_once_with(
            "default", label_selector="HPJob=test-job"
        )
        self.assertEqual(result, ["test-job-pod-0", "test-job-pod-1"])

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.config.load_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CoreV1Api")
    def test_get_logs_from_pod_success(
        self, mock_core_api, mock_load_config, mock_verify_config
    ):
        """Test successful log retrieval from pod"""
        mock_api_instance = MagicMock()
        mock_core_api.return_value = mock_api_instance
        mock_response = MagicMock()
        mock_response.data = b"test logs"
        mock_api_instance.read_namespaced_pod_log.return_value = mock_response

        result = self.job.get_logs_from_pod("test-pod")

        mock_api_instance.read_namespaced_pod_log.assert_called_once_with(
            name="test-pod",
            namespace="default",
            timestamps=True,
            container="test-container",
            _preload_content=False,
        )
        self.assertEqual(result, "test logs")
        
    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.config.load_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CoreV1Api")
    def test_get_logs_from_pod_with_container_name(
        self, mock_core_api, mock_load_config, mock_verify_config
    ):
        """Test log retrieval with specific container name"""
        mock_api_instance = MagicMock()
        mock_core_api.return_value = mock_api_instance
        mock_response = MagicMock()
        mock_response.data = b"test logs"
        mock_api_instance.read_namespaced_pod_log.return_value = mock_response

        result = self.job.get_logs_from_pod("test-pod", "specific-container")

        mock_api_instance.read_namespaced_pod_log.assert_called_once_with(
            name="test-pod",
            namespace="default",
            timestamps=True,
            container="specific-container",
            _preload_content=False,
        )
        self.assertEqual(result, "test logs")

    @patch("kubernetes.client.CoreV1Api")
    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    def test_get_operator_logs(self, mock_verify_config, mock_core_api):
        # Mock only the training operator pod (since we're using label selector)
        mock_operator_pod = MagicMock()
        mock_operator_pod.metadata.name = "training-operator-pod-abc123"
        
        mock_core_api.return_value.list_namespaced_pod.return_value.items = [mock_operator_pod]
        mock_core_api.return_value.read_namespaced_pod_log.return_value = "training operator logs"

        result = HyperPodPytorchJob.get_operator_logs(2.5)

        self.assertEqual(result, "training operator logs")
        # Verify label selector is used
        mock_core_api.return_value.list_namespaced_pod.assert_called_once_with(
            namespace="aws-hyperpod",
            label_selector="hp-training-control-plane"
        )
        mock_core_api.return_value.read_namespaced_pod_log.assert_called_once_with(
            name="training-operator-pod-abc123",
            namespace="aws-hyperpod",
            timestamps=True,
            since_seconds=9000,
        )


class TestLoadHpJob(unittest.TestCase):
    """Test the _load_hp_job function"""

    def test_load_hp_job_with_status(self):
        """Test loading job with status"""
        response = {
            "metadata": {"name": "test-job", "namespace": "default"},
            "spec": {"nproc_per_node": "auto"},
            "status": {"completionTime": "2023-01-01T00:00:00Z", "conditions": []},
        }

        result = _load_hp_job(response)

        self.assertIsInstance(result, HyperPodPytorchJob)
        self.assertEqual(result.metadata.name, "test-job")
        self.assertEqual(result.metadata.namespace, "default")
        self.assertIsInstance(result.status, HyperPodPytorchJobStatus)

    def test_status_with_restart_mode_and_new_fields(self):
        """Test status validates fields written by newer training operators"""
        status = HyperPodPytorchJobStatus.model_validate(
            {
                "restartCount": 1,
                "restartMode": "process_level_restart",
                "rankingPriorityTimeout": "2023-01-01T00:00:00Z",
                "progress": {"checkpoint": {"progressCount": 3, "progressData": "v3"}},
                "podSets": [
                    {
                        "count": 1,
                        "template": {"spec": {"containers": [{"name": "c"}]}},
                        "topologyRequest": {
                            "podIndexLabel": "training.kubeflow.org/replica-index",
                            "subGroupCount": 2,
                            "unconstrained": True,
                            "podSetGroupName": "group",
                            "podSetSliceRequiredTopology": "rack",
                            "podSetSliceSize": 4,
                            "podsetSliceRequiredTopologyConstraints": [
                                {"size": 2, "topology": "block"}
                            ],
                        },
                    }
                ],
            },
            by_name=True,
        )

        self.assertEqual(status.restartMode, "process_level_restart")
        self.assertEqual(status.rankingPriorityTimeout, "2023-01-01T00:00:00Z")
        self.assertEqual(status.progress["checkpoint"].progressCount, 3)
        self.assertEqual(status.progress["checkpoint"].progressData, "v3")
        topology = status.podSets[0].topologyRequest
        self.assertEqual(topology.podIndexLabel, "training.kubeflow.org/replica-index")
        self.assertEqual(topology.subGroupCount, 2)
        self.assertTrue(topology.unconstrained)
        self.assertEqual(topology.podSetGroupName, "group")
        self.assertEqual(topology.podSetSliceRequiredTopology, "rack")
        self.assertEqual(topology.podSetSliceSize, 4)
        constraint = topology.podsetSliceRequiredTopologyConstraints[0]
        self.assertEqual((constraint.size, constraint.topology), (2, "block"))

    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CustomObjectsApi")
    def test_get_with_restart_mode_status(self, mock_custom_api, mock_verify_config):
        """Test get loads a job whose status includes restartMode"""
        mock_custom_api.return_value.get_namespaced_custom_object.return_value = {
            "metadata": {"name": "test-job", "namespace": "default"},
            "spec": {"nproc_per_node": "auto"},
            "status": {"restartCount": 1, "restartMode": "process_level_restart"},
        }

        result = HyperPodPytorchJob.get("test-job", "default")

        self.assertIsInstance(result, HyperPodPytorchJob)
        self.assertEqual(result.status.restartMode, "process_level_restart")
        self.assertEqual(result.status.restartCount, 1)

    def test_load_hp_job_without_status(self):
        """Test loading job without status"""
        response = {
            "metadata": {"name": "test-job", "namespace": "default"},
            "spec": {"nproc_per_node": "auto"},
        }

        result = _load_hp_job(response)

        self.assertIsInstance(result, HyperPodPytorchJob)
        self.assertEqual(result.metadata.name, "test-job")
        self.assertEqual(result.metadata.namespace, "default")
        self.assertIsNone(result.status)


class TestLoadHpJobList(unittest.TestCase):
    """Test the _load_hp_job_list function"""

    def test_load_hp_job_list(self):
        """Test loading job list"""
        response = {
            "items": [
                {
                    "metadata": {"name": "job1", "namespace": "default"},
                    "spec": {"nproc_per_node": "auto"},
                },
                {
                    "metadata": {"name": "job2", "namespace": "test"},
                    "spec": {"nproc_per_node": "2"},
                },
            ]
        }

        result = _load_hp_job_list(response)

        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], HyperPodPytorchJob)
        self.assertIsInstance(result[1], HyperPodPytorchJob)
        self.assertEqual(result[0].metadata.name, "job1")
        self.assertEqual(result[1].metadata.name, "job2")

    def test_load_hp_job_list_empty(self):
        """Test loading empty job list"""
        response = {"items": []}

        result = _load_hp_job_list(response)

        self.assertEqual(len(result), 0)
        self.assertEqual(result, [])


class TestJobWithAcceleratorPartition(unittest.TestCase):
    @patch.object(HyperPodPytorchJob, "verify_kube_config")
    @patch("sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CustomObjectsApi")
    def test_create_success_with_accelerator_partitions(self, mock_custom_api, mock_verify_config):
        # Create job with MIG partition resources
        replica_specs = [
            ReplicaSpec(
                name="pod",
                template=Template(
                    spec=Spec(
                        containers=[
                            Containers(
                                name="test-container",
                                image="test-image",
                                resources=Resources(
                                    requests={"nvidia.com/mig-1g.5gb": "2"},
                                    limits={"nvidia.com/mig-1g.5gb": "2"},
                                ),
                            )
                        ]
                    )
                ),
            )
        ]
        job_with_partitions = HyperPodPytorchJob(
            metadata=Metadata(name="test-job", namespace="default"),
            nproc_per_node="auto",
            replica_specs=replica_specs,
            run_policy=RunPolicy(clean_pod_policy="None"),
        )
        
        mock_api_instance = MagicMock()
        mock_custom_api.return_value = mock_api_instance

        job_with_partitions.create(debug=True)

        mock_verify_config.assert_called_once()
        mock_custom_api.assert_called_once()
        mock_api_instance.create_namespaced_custom_object.assert_called_once()


class TestListAcceleratorPartitionTypes(unittest.TestCase):
    
    @patch('sagemaker.hyperpod.training.hyperpod_pytorch_job.config.load_kube_config')
    @patch('sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CoreV1Api')
    def test_list_accelerator_partition_types_success(self, mock_core_v1_api, mock_load_kube_config):
        """Test listing partition types for valid instance type with available partitions."""
        mock_node = Mock()
        mock_node.status.allocatable = {
            'nvidia.com/mig-1g.5gb': '7',
            'nvidia.com/mig-2g.10gb': '3'
        }

        mock_api_instance = Mock()
        mock_api_instance.list_node.return_value.items = [mock_node]
        mock_core_v1_api.return_value = mock_api_instance

        result = list_accelerator_partition_types('ml.p4d.24xlarge')

        self.assertEqual(result, ['mig-1g.5gb', 'mig-2g.10gb'])
        mock_api_instance.list_node.assert_called_once_with(
            label_selector='node.kubernetes.io/instance-type=ml.p4d.24xlarge'
        )

    @patch('sagemaker.hyperpod.training.hyperpod_pytorch_job.config.load_kube_config')
    @patch('sagemaker.hyperpod.training.hyperpod_pytorch_job.client.CoreV1Api')
    def test_nodes_without_allocatable_resources(self, mock_core_v1_api, mock_load_kube_config):
        """Test nodes without allocatable resources."""
        mock_node = Mock()
        mock_node.status = None

        mock_api_instance = Mock()
        mock_api_instance.list_node.return_value.items = [mock_node]
        mock_core_v1_api.return_value = mock_api_instance

        result = list_accelerator_partition_types('ml.p4d.24xlarge')

        self.assertEqual(result, [])
