# Changelog

## v3.14.0 (2026-12-14)

### Features
- Add the `hyperpod-kubernetes-resource-monitor` subchart (#479), with NCCL RAS job-level state reporting (#480), and install it by default; skip it with `--set hyperpod-kubernetes-resource-monitor.enabled=false` (#481)
- Add the `hyperpod-resource-ownership` and `hyperpod-compute-configuration` subcharts, disabled by default (#485)

### Bug Fixes and Other Changes
- Keep `instance_type` for recipe jobs when the Hub spec omits it (#488)
- Retry the JumpStart invoke in integration tests right after the endpoint is ready (#491)

### Helm Chart Changes
- Bump the inference operator to v3.8 (chart 2.8.3), adding `dynamoSpec` and opt-in global inference gateway routing to the `InferenceEndpointConfig` and `JumpStartModel` CRDs (#482)
- Pin the resource-ownership and compute-configuration webhook images by digest (#486)
- Release Health Monitoring Agent 1.0.3557.0_1.0.529.0, including NVLink 5 Xid 144-150 handling and monitoring for CPU-only nodes (#490)

## v3.13.0 (2026-10-28)

### Bug Fixes and Other Changes
- Clarify cluster-stack listing behavior (#471)
- Sandbox Jinja2 rendering in the standard template `hyp init` create path (#472)

### Helm Chart Changes
- Tolerate the HyperPod node-health-status taint in the training-operator Deployment (#449)
- Update the inference-operator migration tooling: migration guide, ALB controller IAM policy, and `helm_to_addon.sh` (#473)

## v3.12.0 (2026-10-19)

### Features
- Add g7 instance support to the nvidia-device-plugin and aws-efa-k8s-device-plugin (#447)
- Grant the inference operator access to `InferenceGatewayConfig` via RBAC (#463)

### Bug Fixes and Other Changes
- Stabilize integration cluster tests (#469)
- Add compatibility with the Kubernetes Python client 37.x for `list-cluster` (#469)
- Load Kubernetes credentials for `hyp create ray-dashboard-connection` through `load_kubeconfig` (#458)

### Helm Chart Changes
- Upgrade the inference operator to v3.7 with configurable logging priority (#464)
- Update the inference-operator subchart to v3.6 (chart 2.6.0) (#461)
- Bump the hyperpod-inference-operator subchart reference to 2.7.0 (#466)
- Upgrade the GPU operator subchart from v26.3.1 to v26.7.0 (#467)
- Release Health Monitoring Agent 1.0.2710.0_1.0.501.0 with bug fixes and CVE fixes (#468)

## v3.11.0 (2026-09-02)

### Features
- Upgrade the bundled inference operator to v3.5 and add model-weight cache node affinity support to the `InferenceEndpointConfig` and `JumpStartModel` CRDs (#455)

### Bug Fixes and Other Changes
- Use Phi-2 for JumpStart integration tests so inference coverage runs reliably on `ml.g5.8xlarge` instances (#452)

### Helm Chart Changes
- Run NVIDIA and non-NVIDIA health-monitoring agents with `system-node-critical` priority by default, with support for configuring the priority class (#451)
- Make deep-health-check and MPI namespace creation optional and support deploying deep health checks into a configurable, pre-existing namespace (#422)
- Update the inference-operator subchart from 2.4.0 to 2.5.0 and its operator image from v3.4 to v3.5 (#455)

## v3.10.0 (2026-08-21)

### Features
- Add the HyperPod Ray endpoint operator Helm chart (#445)
- Add the `hyp create ray-dashboard-connection` command for retrieving Ray dashboard URLs (#446)

### Bug Fixes
- Render HyperPod recipe templates with a sandboxed Jinja environment (#441)

## v3.9.0 (2026-06-11)

### Features
- Support generic `{ide}-remote` connection types for space access (#414)
- Add v1.1 Space parameters (`queue_name`, `priority` for task governance) and addon version validation warning; bump space template to v1.1.0 (#421)
- Add v1.2 schema support for custom and jumpstart inference endpoints (#417)

### Inference Operator
- Update inference helm chart to v2.1.1 with latest CRDs (init container support, custom service accounts, templated manager config) (#416, #418)
- DPD CRD changes with chart version bump to v3.2; pin operator to amd64 nodes via nodeAffinity; bump inference-operator subchart to v2.2.1 (#427)

### GPU Operator
- Upgrade GPU Operator v25.3.4 → v26.3.1 to remediate CVEs in base images (#415, #419)
- Add ap-south-2 (HYD) ECR regional-values for GPU operator (#424)

### Health Monitoring Agent
- Release Health Monitoring Agent 1.0.1892.0_1.0.424.0 with bug fixes (add 2 min sleep before nvml component checks to prevent missing GPU false positives) (#425)

### Bug Fixes
- Exclude `kubernetes==36.0.0` which breaks EKS auth and relax `pyyaml` pin (#426)
- Rename `lr_warmup_ratio` to `lr_warmup_steps_ratio` to match Hub recipe schema (#428)

## v3.8.0 (2026-04-16)

### Features
- Add Recipe Job Init Experience: `hyp init hyp-recipe-job` command for launching HyperPod recipe jobs (#409)
- Introduce `replica_count` parameter for training jobs; deprecate `node_count` in favor of `replica_count` (#401)

### Bug Fixes
- Exclude `DELETE_COMPLETE` stacks at API level to prevent `ListStacks` throttling (#410)
- Fix `ml.` prefix and wrong MIG profiles for `p6-b200.48xlarge` (#399)
- Fix namespaced-role-and-bindings helm chart bugs (#406)

### Health Monitoring Agent
- Release Health Monitoring Agent 1.0.1481.0_1.0.392.0 with bug fixes (#405)

## v3.7.1 (2026-04-08)

### New Instance Type Support
- Add g7e instance types to HyperPod helm chart values (nvidia/EFA device plugins) (#380)
- Add g7e instance types to Python constants and CLI (#385, #390)
- Add g7e instance types to health-monitoring-agent node affinity (#381)
- Add B300 MIG profiles to GPU operator ConfigMap (#396)
- Add MIG profile support for ml.p6-b300.48xlarge (Blackwell Ultra) (#398)

### Inference Operator
- CRD updates: BYO certificate, RequestLimitsConfig, Custom Kubernetes support (#402)
- Bump hyperpod-inference-operator subchart to v2.1.0 with image tag v3.1 (#402)

### Enhancements
- Support AWS_REGION env var, cluster context fallback, centralize boto3 client creation (#395)
- Handle pagination in cluster stack listing (#394)
- Require --instance-type when specifying accelerator resources (#393)

### Bug Fixes
- Fix EFA field naming in PyTorch job template v1.1: `efa_interfaces` -> `efa`, `efa_interfaces_limit` -> `efa_limit` (#392)
- Fix deep health check nodeSelector label to `sagemaker.amazonaws.com/deep-health-check-status: Passed` (#386)
- Remove non-EFA instance types from EFA device plugin nodeAffinity to prevent CrashLoopBackOff (#389)
- Add missing instance types and fix EFA/memory resource specs (#385)

### Health Monitoring Agent
- Release Health Monitoring Agent 1.0.1434.0_1.0.388.0 (#388)

## v3.7.0 (2026-03-02)

Space CLI
- Added list all functionality and documentation updates
- Disabled traceback for cleaner error output

Inference Operator
- Inference Operator AddOn with NodeAffinity support and version 3.0 update
- Updated hyperpod-inference-operator to version 2.0.0 in HyperPodHelmChart
- Added AddOn migration script and README

#### Enhancements

Monitoring & Observability
- Emit metrics for CLI commands

Testing & Validation
- Added unit tests for inference CRDs
- Added CRD format check for inference

Dependencies & Versions
- Updated GPU operator container toolkit version
- Updated aws-efa-k8s-device-plugin version to 0.5.20

Configuration
- Instance types CRD changes

#### Bug Fixes

- Fixed syntax error in inferenceendpointconfigs by removing tab

## v3.6.0 (2026-01-27)

### Features
* Add EFA support in manifest for training jobs (#345)
* Add end-to-end example documentation (#350)
* Add 4 new HyperPod GA regions (ca-central-1, ap-southeast-3, ap-southeast-4, eu-south-2) (#360)

### Enhancements
* Update documentation for elastic training arguments (#343)
* Upgrade Inference Operator helm chart (#346)
* Update MIG config for GPU operator (#358)
* Release Health Monitoring Agent 1.0.1249.0_1.0.359.0 with enhanced Nvidia timeout analysis and bug fixes (#361)

### Bug Fixes
* Fix canary test failures for GPU quota allocation integration tests (#356)
* Fix region fallback logic for health-monitoring-agent image URIs (#360)
* Remove command flag from init pytorch job integration test (#351)
* Skip expensive integration tests to improve CI performance (#355)


## v.3.5.0 (2025-12-03)

### Features
  * Elastic training support for HyperPodTrainingOperator that is released in Reinvent 2025 keynote 3. This is a method that dynamically scales distributed machine learning operations.


## v.3.4.0 (2025-11-20)

### Features

  * HyperPod Dev Spaces template for data scientists to create, manage, and access interactive ML development environments with configurable resource allocation and namespace isolation
  * Support for KVCaching, intelligent routing, tiered storage, MIG
  * Support for fractional gpu
  * Support KVCache and Intelligent Routing support in template version 1.1
  * User can modify jinja template to add parameters supported by CRD through init experience, for further CLI customization
  * MIG support for model deployment on SageMaker Hyperpod Inference


## v.3.3.1 (2025-10-30)

### Features

  * Describe cluster command
    * User can use hyp describe cluster to learn more info about hp clusters
  * Jinja template handling logic for inference and training
    * User can modify jinja template to add parameters supported by CRD through init experience of inference and training, for further CLI customization
  * Cluster creation template versioning
    * User can choose cloudformation template version through cluster creation expeirence
  * KVCache and intelligent routing for HyperPod Inference
    * InferenceEndpointConfig CRD supported is updated to v1
    * KVCache and Intelligent Routing support is added in template version 1.1


## v.3.3.0 (2025-09-23)

### Features

  * Init Experience
    * Init, Validate, and Create JumpStart endpoint, Custom endpoint, and PyTorch Training Job with local configuration
  * Cluster management 
    * Bug fixes for cluster creation
    

## v.3.2.2 (2025-09-10)

### Features

  * Fix for production canary failures caused by bad training job template.
  * New version for Health Monitoring Agent (1.0.790.0_1.0.266.0) with minor improvements and bug fixes.

## v3.2.1 (2025-08-27)

### Features

 * Cluster management 
   * Bug Fixes with cluster creation
   * Enable cluster template to be installed with hyperpod CLI .

## v3.2.0 (2025-08-25)

### Features

 * Cluster management 
   * Creation of cluster stack 
   * Describing and listing a cluster stack 
   * Updating a cluster 
 * Init Experience 
   * Init, Validate, Create with local configurations
 

## v3.1.0 (2025-08-13)

### Features
 * Task Governance feature for training jobs.


## v3.0.2 (2025-07-31)

### Features

 * Update volume flag to support hostPath and PVC
 * Add an option to disable the deployment of KubeFlow TrainingOperator
 * Enable telemetry for CLI

## v3.0.0 (2025-07-10)

### Features

 * Training Job - Create, List , Get 
 * Inference Jumpstart - Create , List, Get, Invoke
 * Inference Custom - Create , List, Get, Invoke
 * Observability changes

## v2.0.0 (2024-12-04)

### Features

- feature: The HyperPod CLI now support ([Hyperpod recipes](https://github.com/aws/sagemaker-hyperpod-recipes.git)). The HyperPod recipes enable customers to get started training and fine-tuning popular publicly-available foundation models like Llama 3.1 405B in minutes. Learn more ([here](https://github.com/aws/sagemaker-hyperpod-recipes.git)).

## v1.0.0 (2024-09-09)

### Features

- feature: Add support for SageMaker HyperPod CLI




