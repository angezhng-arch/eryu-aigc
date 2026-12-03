import { Suspense } from 'react';
import PipelinePage from '@/components/pipelines/PipelinePage';

export default function StandardPipelinePage() {
  return (
    <Suspense fallback={null}>
      <PipelinePage
        pipeline="standard"
        title="防诈提示短视频"
        subtitle="输入防诈提示主题或完整文案，生成面向老年人的图文或动态宣传短片"
      />
    </Suspense>
  );
}
