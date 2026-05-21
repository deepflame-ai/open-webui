<script lang="ts">
	import { showSidebar } from '$lib/stores';

	const trameUrl = 'http://localhost:8081';
	const visualizerUrl = 'http://localhost:8093';

	let viewerMode: 'trame' | 'visualizer' = 'trame';
	$: activeViewerUrl = viewerMode === 'trame' ? trameUrl : visualizerUrl;
	$: activeViewerName = viewerMode === 'trame' ? 'DeepFlame trame Viewer' : 'ParaViewWeb Visualizer';

</script>

<svelte:head>
	<title>DeepFlame CFD</title>
</svelte:head>

<div
	class="flex h-screen max-h-[100dvh] w-full max-w-full transition-width duration-200 ease-in-out bg-white dark:bg-gray-950 text-gray-900 dark:text-gray-100 {$showSidebar
		? 'md:max-w-[calc(100%-var(--sidebar-width))]'
		: ''}"
>
	<main class="flex-1 min-w-0 flex flex-col">
		<div class="px-4 lg:px-6 py-2 border-b border-gray-200 dark:border-gray-850 flex items-center justify-between gap-4">
			<div class="min-w-0">
				<div class="font-semibold truncate">{activeViewerName}</div>
				<div class="text-xs text-gray-500 truncate">DeepFlame/OpenFOAM case loaded by the viewer service</div>
			</div>

			<div class="flex items-center gap-2">
				<div class="flex rounded-lg bg-gray-100 dark:bg-gray-900 p-1 text-xs">
					<button
						class="px-3 py-1 rounded-md transition {viewerMode === 'trame'
							? 'bg-white dark:bg-gray-800 shadow-sm'
							: 'text-gray-500 hover:text-gray-900 dark:hover:text-gray-100'}"
						on:click={() => (viewerMode = 'trame')}
					>
						trame
					</button>
					<button
						class="px-3 py-1 rounded-md transition {viewerMode === 'visualizer'
							? 'bg-white dark:bg-gray-800 shadow-sm'
							: 'text-gray-500 hover:text-gray-900 dark:hover:text-gray-100'}"
						on:click={() => (viewerMode = 'visualizer')}
					>
						ParaViewWeb
					</button>
				</div>
				<a
					class="text-xs px-3 py-1.5 rounded-lg bg-gray-100 hover:bg-gray-200 dark:bg-gray-850 dark:hover:bg-gray-800"
					href={activeViewerUrl}
					target="_blank"
					rel="noreferrer"
				>
					Open viewer
				</a>
			</div>
		</div>

		<div class="flex-1 min-h-0 p-1 lg:p-2">
			<iframe
				src={activeViewerUrl}
				class="w-full h-full border border-gray-200 dark:border-gray-850 rounded-lg bg-white"
				title={activeViewerName}
			/>
		</div>
	</main>
</div>
