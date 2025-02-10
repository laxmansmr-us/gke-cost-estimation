from kubernetes import client, config

# Check https://cloud.google.com/kubernetes-engine/pricing for latest values
vCPU_monthly = 35.77
memory_monthly = 3.956746
eph_memory_monthly = 0.044019

def normalize_cpuunit(value):
    if value[-1:] == "m":
        unit = value[-1:]
        value = int(value[:-1]) / 1000
        return value
    else:
        return value

def normalize_memunit(value):
    unit = value[-2:]
    value = int(value[:-2])

    # Define conversion factors to GiB
    conversion_factors = {
        'Ki': 1 / (1024 ** 2),
        'Mi': 1 / 1024,
        'Gi': 1,
    }
    if unit in conversion_factors:
        gib_value = value * conversion_factors[unit]
        return gib_value
    else:
        return None  # Unit not recognized

# kubeconfig should be present for authentication
config.load_kube_config()
api_client = client.CoreV1Api()
# NOTE: Add pod names, you'd like to monitor
pod_names = ["pod-name"]
# NOTE: Add container names internal to pods, you'd like to monitor
container_names = ["container-name"]

cpu_sum = 0
memory_sum = 0
eph_memory_sum = 0

# NOTE: Change the namespace as desired
pods = api_client.list_namespaced_pod("default")
for pod in pods.items:
    found_pod = False
    for pod_name in pod_names:
        if pod_name in pod.metadata.name:
            found_pod = True
    if found_pod:
        for container in pod.spec.containers:
            if container.name in container_names:
                # In GKE Autopilot if limtis are set, resources.requests are not considered
                cpu_cost = normalize_cpuunit(container.resources.limits["cpu"]) * vCPU_monthly
                memory_cost = normalize_memunit(container.resources.limits["memory"]) * memory_monthly
                eph_memory_cost = normalize_memunit(container.resources.limits["ephemeral-storage"]) * eph_memory_monthly
                print(f"{pod.metadata.name} cost:\t    CPU: {cpu_cost}\t    MEM: {memory_cost}\t   EPH_MEM: {eph_memory_cost}\t")
                cpu_sum += cpu_cost
                memory_sum += memory_cost
                eph_memory_sum += eph_memory_cost

print("================================================================================================")
print(f"Complete cost:\t   CPU: {cpu_sum}\t     MEM: {memory_sum}\t       EPH_MEM: {eph_memory_sum}\t")